using System;
using System.Collections;
using System.IO;
using Cysharp.Threading.Tasks;
using Mudit.Core.Enums;
using Mudit.Core.Interfaces.Services;
using Mudit.Core.ScriptableObjects.Data;
using Mudit.Core.Services.SaveService;
using Mudit.Core.Services.SaveSlotManager;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

namespace Mudit.Core.Tests
{
	// SaveService and SaveSlotManager against a temporary folder: never the game's real saves.
	public class SaveTests
	{
		[Serializable]
		class Player { public string name; public int score; }

		[Serializable]
		class Progress : ISaveableData
		{
			public int level, coins;
			public string SaveKey => "progress";
			public int SaveVersion => 1;
		}

		// EditMode's test runner needs a compiler-made iterator, not UniTask's own, around every async test and setup.
		static IEnumerator Run(Func<UniTask> body) { yield return UniTask.ToCoroutine(body); }

		string root;
		ServiceData settings;
		SaveService saves;
		SaveSlotManager slots;

		[UnitySetUp]
		public IEnumerator SetUp() => Run(async () =>
		{
			root = Path.Combine(Path.GetTempPath(), "mudit-save-tests-" + Guid.NewGuid().ToString("N"));
			settings = ScriptableObject.CreateInstance<ServiceData>();
			saves = new SaveService { RootOverride = root };
			await saves.InitializeAsync(settings);
			slots = new SaveSlotManager(saves) { RootOverride = root };
			await slots.InitializeAsync(settings);
		});

		[TearDown]
		public void TearDown()
		{
			if (Directory.Exists(root)) Directory.Delete(root, true);
			UnityEngine.Object.DestroyImmediate(settings);
		}

		[UnityTest]
		public IEnumerator EveryMode_LoadsWhatItSaved([Values] SaveMode mode) => Run(async () =>
		{
			await saves.SaveAsync("player", new Player { name = "Alice", score = 42 }, mode);
			var result = await saves.LoadAsync<Player>("player", mode);
			Assert.IsTrue(result.Success);
			Assert.AreEqual("Alice", result.Data.name);
			Assert.AreEqual(42, result.Data.score);
		});

		[UnityTest]
		public IEnumerator SaveableData_UsesItsOwnKeyAndVersion() => Run(async () =>
		{
			await saves.SaveAsync(new Progress { level = 5, coins = 300 }, SaveMode.Plain);
			var result = await saves.LoadAsync<Progress>(SaveMode.Plain);
			Assert.IsTrue(result.Success);
			Assert.AreEqual(5, result.Data.level);
			Assert.AreEqual(300, result.Data.coins);
			Assert.AreEqual(1, result.Version);
			Assert.IsTrue(await saves.ExistsAsync("progress"));
		});

		[UnityTest]
		public IEnumerator Exists_Delete_AndDeleteAll() => Run(async () =>
		{
			Assert.IsFalse(await saves.ExistsAsync("a"));
			await saves.SaveAsync("a", new Player { name = "A" }, SaveMode.Plain);
			await saves.SaveAsync("b", new Player { name = "B" }, SaveMode.Plain);
			Assert.IsTrue(await saves.ExistsAsync("a"));

			await saves.DeleteAsync("a");
			Assert.IsFalse(await saves.ExistsAsync("a"));
			Assert.IsTrue(await saves.ExistsAsync("b"));

			await saves.DeleteAllAsync();
			Assert.IsFalse(await saves.ExistsAsync("b"));
		});

		[UnityTest]
		public IEnumerator LoadingAMissingKey_Fails() => Run(async () =>
			Assert.IsFalse((await saves.LoadAsync<Player>("missing", SaveMode.Plain)).Success));

		[UnityTest]
		public IEnumerator SavingAgain_Overwrites() => Run(async () =>
		{
			await saves.SaveAsync("player", new Player { name = "First", score = 1 }, SaveMode.Plain);
			await saves.SaveAsync("player", new Player { name = "Second", score = 2 }, SaveMode.Plain);
			var result = await saves.LoadAsync<Player>("player", SaveMode.Plain);
			Assert.AreEqual("Second", result.Data.name);
			Assert.AreEqual(2, result.Data.score);
		});

		[UnityTest]
		public IEnumerator Slots_CreateDeleteAndList() => Run(async () =>
		{
			Assert.IsFalse(await slots.SlotExistsAsync(2));
			await slots.CreateSlotAsync(2);
			Assert.IsTrue(await slots.SlotExistsAsync(2));
			CollectionAssert.AreEquivalent(new[] { 0, 2 }, await slots.GetUsedSlotsAsync()); // 0 is active from the start

			await slots.DeleteSlotAsync(2);
			Assert.IsFalse(await slots.SlotExistsAsync(2));
		});

		[UnityTest]
		public IEnumerator Slots_KeepTheirDataApart() => Run(async () =>
		{
			await saves.SaveAsync("player", new Player { name = "Slot0" }, SaveMode.Plain);
			await slots.CreateSlotAsync(1);
			await slots.SetActiveSlotAsync(1);
			Assert.IsFalse(await saves.ExistsAsync("player"), "a new slot starts empty");
			await saves.SaveAsync("player", new Player { name = "Slot1" }, SaveMode.Plain);

			await slots.SetActiveSlotAsync(0);
			Assert.AreEqual("Slot0", (await saves.LoadAsync<Player>("player", SaveMode.Plain)).Data.name);
			await slots.SetActiveSlotAsync(1);
			Assert.AreEqual("Slot1", (await saves.LoadAsync<Player>("player", SaveMode.Plain)).Data.name);
		});

		[UnityTest]
		public IEnumerator ActiveSlot_IsRememberedAcrossRestarts() => Run(async () =>
		{
			await slots.CreateSlotAsync(2);
			await slots.SetActiveSlotAsync(2);
			var restarted = new SaveSlotManager(saves) { RootOverride = root };
			await restarted.InitializeAsync(settings);
			Assert.AreEqual(2, restarted.ActiveSlot);
		});

		[Test]
		public void OutOfRangeSlots_Throw()
		{
			Assert.Throws<ArgumentOutOfRangeException>(() => slots.SetActiveSlotAsync(-1).GetAwaiter().GetResult());
			Assert.Throws<ArgumentOutOfRangeException>(() => slots.SetActiveSlotAsync(slots.MaxSlots).GetAwaiter().GetResult());
		}

		[Test]
		public void TheTestsNeverUseRealSaves() =>
			StringAssert.DoesNotStartWith(Application.persistentDataPath, root);
	}
}

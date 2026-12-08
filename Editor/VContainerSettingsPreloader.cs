using System.Linq;
using UnityEditor;
using UnityEngine;
using VContainer.Unity;

namespace Mudit.Core.Editor
{
	// VContainer only finds its settings through Preloaded Assets, which an imported sample can't set.
	[InitializeOnLoad]
	static class VContainerSettingsPreloader
	{
		static VContainerSettingsPreloader() => EditorApplication.delayCall += EnsurePreloaded;

		static void EnsurePreloaded()
		{
			var preloaded = PlayerSettings.GetPreloadedAssets().ToList();
			if (preloaded.Any(a => a is VContainerSettings))
				return;

			string guid = AssetDatabase.FindAssets("t:VContainerSettings").FirstOrDefault();
			if (guid == null)
				return;

			string path = AssetDatabase.GUIDToAssetPath(guid);
			preloaded.RemoveAll(a => a == null);
			preloaded.Add(AssetDatabase.LoadAssetAtPath<VContainerSettings>(path));
			PlayerSettings.SetPreloadedAssets(preloaded.ToArray());
			Debug.Log($"[Mudit] Registered {path} as a preloaded asset so VContainer can find the RootLifetimeScope.");
		}
	}
}

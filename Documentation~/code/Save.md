---
summary: Saving: SaveService (keyed or typed saves, plain/compressed/encrypted, versioned envelopes) and SaveSlotManager (numbered slots and the active slot).
system: Save
paths:
  - Runtime/Services/SaveService/
  - Runtime/Services/SaveSlotManager/
  - Runtime/Interfaces/Services/ISaveService.cs
  - Runtime/Interfaces/Services/ISaveSlotManager.cs
  - Runtime/Interfaces/Services/ISaveableData.cs
  - Runtime/Interfaces/Services/SaveResult.cs
  - Runtime/Enums/SaveMode.cs
  - Runtime/Serializables/Configurations/SaveConfig.cs
related: [Boot, Samples]
---

# Save

**`ISaveService` saves data in two ways:**
- by key: `SaveAsync(key, data)` and `LoadAsync<T>(key)`
- by type, for `ISaveableData`: `SaveAsync(data)` and `LoadAsync<T>()`

Files go under `Application.persistentDataPath/saves`. `SaveSerializer` wraps the data in a versioned `SaveEnvelope`, as JSON, then applies the `SaveMode`:
- `Plain`
- `Compressed` (GZip)
- `Encrypted` (AES, the default)
- `EncryptedCompressed`

A load returns `SaveResult<T>`: success, data and version.

**`ISaveSlotManager` handles numbered slots** (`SaveConfig.maxSlots`, 3 by default). Each slot is a `saves/slot_<n>` folder. The active slot is remembered in `slot_index.json`, and setting it points the save service's base path at that slot.

## Files

| File | What it does |
|---|---|
| `Runtime/Services/SaveService/SaveService.cs` | Keyed and typed save/load, exists, delete, delete all; base path. Warns when the encryption key is still the placeholder. |
| `Runtime/Services/SaveService/SaveSerializer.cs` | Envelope, JSON, GZip and AES; serialize and deserialize. |
| `Runtime/Services/SaveService/SaveEnvelope.cs` | The versioned wrapper written to disk. |
| `Runtime/Services/SaveSlotManager/SaveSlotManager.cs` | Slots: create, delete, list, check, set active (persisted in `slot_index.json`). |
| `Runtime/Interfaces/Services/ISaveService.cs` | The save interface. |
| `Runtime/Interfaces/Services/ISaveSlotManager.cs` | The slot interface. |
| `Runtime/Interfaces/Services/ISaveableData.cs` | Data that knows its own save key, for typed save/load. |
| `Runtime/Interfaces/Services/SaveResult.cs` | Load result: success, data, version; `Fail()`. |
| `Runtime/Enums/SaveMode.cs` | `Encrypted`, `Plain`, `Compressed`, `EncryptedCompressed`. |
| `Runtime/Serializables/Configurations/SaveConfig.cs` | Encryption key and max slots (in `ServiceData`). |

## Gotchas

- **Change the encryption key** in `ServiceData → SaveConfig` before shipping. Until then `SaveService` warns at boot.
- **The sample's `TestWorker` runs save self-tests on every main-menu load and ends by deleting every save** (`DeleteAllAsync`). Games that import the sample must remove it before they save anything. See [Samples](Samples.md).

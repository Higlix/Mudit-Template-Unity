using System.Runtime.CompilerServices;

// Lets the package's tests point the save services at a temporary folder (SaveService/SaveSlotManager.RootOverride).
[assembly: InternalsVisibleTo("Mudit.Core.Tests")]

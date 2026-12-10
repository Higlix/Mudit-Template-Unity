using VContainer;
using VContainer.Unity;

namespace Mudit.Samples.LifetimeScopes
{
	// Empty, but it must exist: SceneLoaderService finds a scene's scope by name to inject its views.
	public class MainMenuLifetimeScope : LifetimeScope
	{
		protected override void Configure(IContainerBuilder builder)
		{
		}
	}
}
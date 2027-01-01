# Black Market Reds and Heart of the Abyss: source code

For SPT 5.0.x.

| Folder | What it is |
|---|---|
| `BlackMarketReds` | Server mod 1.6.0: 70 red items with rarity tiers and a config page |
| `HeartOfTheAbyss` | Server mod 1.1.1: the blue gem |
| `model-tools` | Python scripts that create the 70 models, textures and game bundles |

## Build a mod

You need the .NET 10 SDK. Open a terminal in the mod's folder and run:

```
dotnet build -c Release -p:SptRuntime="D:\Spve\SPT_Runtime"
```

The DLL is written to `bin\Release\net10.0`. Copy it over the one in
`SPT_Runtime\user\mods\<mod name>` while the server is closed. For BlackMarketReds, also copy the
`wwwroot` folder there: it holds the style and pictures of the config page.

The 3D bundles are not in this package. They are in the installed mod, under `bundles`.

## Where things are (BlackMarketReds)

- `BlackMarketReds.cs`: adds the items and hooks them into the loot of every map
- `RedSettings.cs`: reads `config.json`, puts `config.user.json` on top, saves changes
- `RedConfigPage.razor` and `wwwroot`: the config page at `/black-market-reds`
- `RedLoot.cs`: puts the items into containers and loose loot
- `items.json`: names, prices, sizes, rarity
- `config.json`: the default spawn chances, rarity weights and tech maps
- `bundles.json`: tells the game where the models are

Do not change an item's `id` after you have used it. Saved profiles refer to it.

SPT skips a mod class if another mod already uses the same namespace and class name,
so give a copy of this mod its own namespace, class names, `ModGuid` and item ids.

## Rebuild the models (optional)

You need Python 3.12 or newer:

```
pip install numpy scipy pillow trimesh embreex UnityPy etcpak
python preview.py
python bundle.py "D:\Spve\EscapeFromTarkov_Data\StreamingAssets\Windows\assets\content\items\barter\item_barter_valuable_egg\item_barter_valuable_egg.bundle"
```

- `items.py`: the 70 designs
- `kit.py`: modelling, texture baking and preview rendering
- `preview.py`: bakes the models and writes `sheet.png`. Add numbers (0 to 69) to do only some of them.
  It bakes 2048 textures, so all 70 take a while. Set `S=1024` for a quicker, softer bake.
- `bundle.py`: turns the baked models into bundles, in the `bundles` folder. It only reads the game's
  Golden Egg bundle as a template and does not change it.
- `u6.py`: makes UnityPy work with Unity 6000.5 files

On Windows the text on some models needs a bold DejaVu font (`DejaVuSans-Bold.ttf` and
`DejaVuSansMono-Bold.ttf`) in the `model-tools` folder.

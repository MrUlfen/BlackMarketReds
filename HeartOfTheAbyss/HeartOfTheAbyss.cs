using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Helpers.Server;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using SPTarkov.Server.Core.Models.Enums;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;
using SPTarkov.Server.Core.Services.Modding.Custom;

namespace HeartOfTheAbyss;

public sealed record ModMetadata : IModMetadata
{
    public string ModGuid { get; init; } = "com.heartoftheabyss.spt";
    public string Name { get; init; } = "HeartOfTheAbyss";
    public string Author { get; init; } = "HeartOfTheAbyss";
    public List<string>? Contributors { get; init; }
    public SemanticVersioning.Version Version { get; init; } = new("1.1.1");
    public SemanticVersioning.Range SptVersion { get; init; } = new("~5.0.0");
    public bool HasPrepatcher { get; init; }
    public List<string>? Incompatibilities { get; init; }
    public Dictionary<string, SemanticVersioning.Range>? ModDependencies { get; init; }
    public string? Url { get; init; }
    public string License { get; init; } = "MIT";
}

public sealed record ModConfig
{
    public double HandbookPrice { get; init; } = 3_000_000;
    public double FleaPrice { get; init; } = 3_200_000;
    public double ContainerChancePercent { get; init; } = 0.1;
    public double LooseChancePercent { get; init; } = 0.3;

    public static ModConfig Parse(string json)
    {
        var config = JsonSerializer.Deserialize<ModConfig>(json, new JsonSerializerOptions
        {
            PropertyNameCaseInsensitive = true,
            ReadCommentHandling = JsonCommentHandling.Skip,
            AllowTrailingCommas = true,
        }) ?? new ModConfig();

        return config with
        {
            HandbookPrice = Math.Max(1, config.HandbookPrice),
            FleaPrice = Math.Max(1, config.FleaPrice),
            ContainerChancePercent = Math.Clamp(config.ContainerChancePercent, 0, 99),
            LooseChancePercent = Math.Clamp(config.LooseChancePercent, 0, 99),
        };
    }
}

// Items must be registered before profiles load, so this runs at Preload.
[Injectable(TypePriority = OnLoadOrder.Preload + 10)]
public sealed class HeartOfTheAbyssMod(
    CustomItemService customItemService,
    TemplateTable templateTable,
    LocationTable locationTable,
    ModHelper modHelper,
    ISptLogger<HeartOfTheAbyssMod> logger) : IOnLoad
{
    // Never change this id: saved profiles refer to it.
    public static readonly MongoId GemId = new("6955a1c07e3d4b92f0a81c01");

    // The vanilla item whose size, sounds and trader categories are reused.
    // Must match the key in bundles.json and the path under bundles/.
    private const string GemBundle = "assets/content/items/barter/redvaluables_mod/item_red_abyssal_gem.bundle";

    private static readonly MongoId Donor = ItemTpl.BARTER_GOLDEN_EGG;

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        try
        {
            Load();
        }
        catch (Exception ex)
        {
            logger.Error($"[HeartOfTheAbyss] Failed to load: {ex}");
        }

        return Task.CompletedTask;
    }

    private void Load()
    {
        var assembly = Assembly.GetExecutingAssembly();
        var config = ReadConfig(assembly);

        if (!templateTable.Items.TryGetValue(Donor, out var donor))
        {
            logger.Error("[HeartOfTheAbyss] Base item (Golden egg) not found, item was not added.");
            return;
        }

        var handbookParent = templateTable.Handbook.Items.FirstOrDefault(i => i.Id == Donor)?.ParentId.ToString()
            ?? "5b47574386f77428ca22b2f1"; // Handbook category: Valuables

        var result = customItemService.CreateItemFromClone(new NewItemFromCloneDetails
        {
            ItemTplToClone = Donor,
            NewId = GemId,
            ParentId = donor.Parent,
            NewItemName = "barter_red_abyssal_gem",
            AddToHandbook = true,
            HandbookParentId = handbookParent,
            HandbookPriceRoubles = config.HandbookPrice,
            AddToFleaPriceDb = true,
            FleaPriceRoubles = config.FleaPrice,
            Locales = new Dictionary<string, LocaleDetails>
            {
                ["en"] = new()
                {
                    Name = "Heart of the Abyss",
                    ShortName = "Abyss",
                    Description =
                        "A flawless deep-blue gemstone, cut by hand and far too large to be on any public record. It left a "
                        + "private vault in Tarkov during the first days of the conflict, and nobody who has carried "
                        + "it since has kept it for long. Collectors will pay a fortune and ask no questions.",
                },
            },
            OverrideProperties = new TemplateItemProperties
            {
                Prefab = new Prefab { Path = GemBundle, Rcid = "" },
                BackgroundColor = "red",
                RarityPvE = "Superrare",
                Weight = 0.1,
                CanSellOnRagfair = true,
                ExaminedByDefault = false,
                ExamineExperience = 100,
                LootExperience = 100,
            },
        }, assembly);

        if (!result.Success)
        {
            logger.Error($"[HeartOfTheAbyss] Item was not added: {string.Join("; ", result.Errors ?? [])}");
            return;
        }

        // Loot tables are loaded lazily; these run when a map's loot is generated.
        foreach (var location in locationTable.GetDictionary().Values)
        {
            location?.StaticLoot?.AddTransformer(loot =>
            {
                LootInjector.AddToContainers(loot, GemId, config.ContainerChancePercent);
                return loot;
            });
            location?.LooseLoot?.AddTransformer(loot =>
            {
                LootInjector.AddToLooseLoot(loot, GemId, config.LooseChancePercent);
                return loot;
            });
        }

        logger.Success($"[HeartOfTheAbyss] Heart of the Abyss loaded (id {GemId}, value {config.HandbookPrice:N0} RUB).");
    }

    private ModConfig ReadConfig(Assembly assembly)
    {
        try
        {
            return ModConfig.Parse(File.ReadAllText(System.IO.Path.Combine(modHelper.GetAbsolutePathToModFolder(assembly), "config.json")));
        }
        catch (Exception ex)
        {
            logger.Warning($"[HeartOfTheAbyss] Could not read config.json, using defaults: {ex.Message}");
            return new ModConfig();
        }
    }
}

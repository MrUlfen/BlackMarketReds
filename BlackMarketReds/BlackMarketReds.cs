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

// SPT skips a mod class whose namespace + name is already used by another mod, so keep these names unique.
namespace BlackMarketReds;

public sealed record BlackMarketRedsMetadata : IModMetadata
{
    public string ModGuid { get; init; } = "com.blackmarketreds.spt";
    public string Name { get; init; } = "BlackMarketReds";
    public string Author { get; init; } = "BlackMarketReds";
    public List<string>? Contributors { get; init; }
    public SemanticVersioning.Version Version { get; init; } = new("1.5.0");
    public SemanticVersioning.Range SptVersion { get; init; } = new("~5.0.0");
    public bool HasPrepatcher { get; init; }
    public List<string>? Incompatibilities { get; init; }
    public Dictionary<string, SemanticVersioning.Range>? ModDependencies { get; init; }
    public string? Url { get; init; }
    public string License { get; init; } = "MIT";
}

public sealed record RedConfig
{
    public double ContainerChancePercent { get; init; } = 0.6;
    public double LooseChancePercent { get; init; } = 1.5;
    public List<string> TechMaps { get; init; } = ["laboratory", "laboratory_dark", "laboratory_event", "rezervbase", "icebreaker"];
    public double TechContainerChancePercent { get; init; } = 1.0;
    public double TechLooseChancePercent { get; init; } = 1.0;
    public double DocumentContainerChancePercent { get; init; } = 0.5;
    public double DocumentLooseChancePercent { get; init; } = 5.0;
    public double MedicalContainerChancePercent { get; init; } = 0.5;
    public double MedicalLooseChancePercent { get; init; } = 1.0;
    public Dictionary<string, double> RarityWeights { get; init; } = new()
    {
        ["Common"] = 100, ["Uncommon"] = 50, ["Rare"] = 20, ["Epic"] = 8, ["Legendary"] = 4,
    };

    public bool TryGetWeight(string rarity, out double weight)
    {
        foreach (var (name, value) in RarityWeights)
        {
            if (string.Equals(name, rarity, StringComparison.OrdinalIgnoreCase))
            {
                weight = Math.Max(0, value);
                return true;
            }
        }

        weight = 0;
        return false;
    }
}

public sealed record RedItem
{
    public required string Id { get; init; }
    public string Category { get; init; } = "treasure";
    public string Rarity { get; init; } = "Common";
    public required string Name { get; init; }
    public required string ShortName { get; init; }
    public required string Description { get; init; }
    public required string Bundle { get; init; }
    public int Width { get; init; } = 1;
    public int Height { get; init; } = 1;
    public double WeightKg { get; init; } = 0.5;
    public double HandbookPrice { get; init; }
    public double FleaPrice { get; init; }
}

// Items must be registered before profiles load, so this runs at Preload.
[Injectable(TypePriority = OnLoadOrder.Preload + 11)]
public sealed class BlackMarketRedsMod(
    CustomItemService customItemService,
    TemplateTable templateTable,
    LocationTable locationTable,
    ModHelper modHelper,
    ISptLogger<BlackMarketRedsMod> logger) : IOnLoad
{
    private const string Tag = "[BlackMarketReds]";
    private static readonly MongoId Donor = ItemTpl.BARTER_GOLDEN_EGG;
    private static readonly JsonSerializerOptions Json = new()
    {
        PropertyNameCaseInsensitive = true,
        ReadCommentHandling = JsonCommentHandling.Skip,
        AllowTrailingCommas = true,
    };

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        try
        {
            Load();
        }
        catch (Exception ex)
        {
            logger.Error($"{Tag} Failed to load: {ex}");
        }

        return Task.CompletedTask;
    }

    private void Load()
    {
        var assembly = Assembly.GetExecutingAssembly();
        var folder = modHelper.GetAbsolutePathToModFolder(assembly);
        var items = JsonSerializer.Deserialize<List<RedItem>>(File.ReadAllText(System.IO.Path.Combine(folder, "items.json")), Json) ?? [];
        var config = ReadConfig(folder);

        if (!templateTable.Items.TryGetValue(Donor, out var donor))
        {
            logger.Error($"{Tag} Base item (Golden egg) not found, no items were added.");
            return;
        }

        var handbookParent = templateTable.Handbook.Items.FirstOrDefault(i => i.Id == Donor)?.ParentId.ToString()
            ?? "5b47574386f77428ca22b2f1"; // Handbook category: Valuables

        var added = new List<(MongoId Id, double Weight, string Category)>();
        foreach (var item in items)
        {
            try
            {
                var result = customItemService.CreateItemFromClone(Describe(item, donor.Parent, handbookParent), assembly);
                if (result.Success)
                {
                    if (!config.TryGetWeight(item.Rarity, out var weight))
                    {
                        logger.Warning($"{Tag} {item.Name} has unknown rarity \"{item.Rarity}\", so it will not spawn.");
                    }

                    added.Add((new MongoId(item.Id), weight, item.Category.ToLowerInvariant()));
                }
                else
                {
                    logger.Error($"{Tag} {item.Name} was not added: {string.Join("; ", result.Errors ?? [])}");
                }
            }
            catch (Exception ex)
            {
                logger.Error($"{Tag} {item.Name} was not added: {ex.Message}");
            }
        }

        var treasure = Spawning(added, "treasure");
        var tech = Spawning(added, "tech");
        var documents = Spawning(added, "document");
        var medical = Spawning(added, "medical");
        var electronics = templateTable.Items.Values.Where(i => i.Parent == RedLoot.ElectronicsParent).Select(i => i.Id).ToHashSet();
        var techMaps = config.TechMaps.ToHashSet(StringComparer.OrdinalIgnoreCase);
        var foundTechMaps = new List<string>();

        foreach (var location in locationTable.GetDictionary().Values)
        {
            if (location is null)
            {
                continue;
            }

            location.StaticLoot?.AddTransformer(loot =>
            {
                RedLoot.AddToContainers(loot, treasure, config.ContainerChancePercent, RedLoot.CanHoldJewelry);
                return loot;
            });
            location.LooseLoot?.AddTransformer(loot =>
            {
                RedLoot.AddToLooseLoot(loot, treasure, config.LooseChancePercent, RedLoot.Jewelry);
                return loot;
            });

            location.StaticLoot?.AddTransformer(loot =>
            {
                RedLoot.AddToContainers(loot, documents, config.DocumentContainerChancePercent, RedLoot.IsDocumentContainer);
                return loot;
            });
            location.LooseLoot?.AddTransformer(loot =>
            {
                RedLoot.AddToLooseLoot(loot, documents, config.DocumentLooseChancePercent, RedLoot.Intelligence);
                return loot;
            });

            location.StaticLoot?.AddTransformer(loot =>
            {
                RedLoot.AddToContainers(loot, medical, config.MedicalContainerChancePercent, RedLoot.IsMedicalContainer);
                return loot;
            });
            location.LooseLoot?.AddTransformer(loot =>
            {
                RedLoot.AddToLooseLoot(loot, medical, config.MedicalLooseChancePercent, RedLoot.RareMedical);
                return loot;
            });

            var mapId = location.Base?.Id;
            if (mapId is null || !techMaps.Contains(mapId))
            {
                continue;
            }

            foundTechMaps.Add(mapId);
            location.StaticLoot?.AddTransformer(loot =>
            {
                RedLoot.AddToContainers(loot, tech, config.TechContainerChancePercent, RedLoot.IsTechContainer);
                return loot;
            });
            location.LooseLoot?.AddTransformer(loot =>
            {
                RedLoot.AddToLooseLoot(loot, tech, config.TechLooseChancePercent, electronics);
                return loot;
            });
        }

        logger.Success($"{Tag} {added.Count} of {items.Count} red items added. Tech items spawn on: {string.Join(", ", foundTechMaps)}.");
    }

    private static List<(MongoId Id, double Weight)> Spawning(List<(MongoId Id, double Weight, string Category)> added, string category) =>
        added.Where(a => a.Weight > 0 && a.Category == category).Select(a => (a.Id, a.Weight)).ToList();

    private static NewItemFromCloneDetails Describe(RedItem item, MongoId parent, string handbookParent) => new()
    {
        ItemTplToClone = Donor,
        NewId = new MongoId(item.Id),
        ParentId = parent,
        NewItemName = System.IO.Path.GetFileNameWithoutExtension(item.Bundle),
        AddToHandbook = true,
        HandbookParentId = handbookParent,
        HandbookPriceRoubles = Math.Max(1, item.HandbookPrice),
        AddToFleaPriceDb = true,
        FleaPriceRoubles = Math.Max(1, item.FleaPrice),
        Locales = new Dictionary<string, LocaleDetails>
        {
            ["en"] = new() { Name = item.Name, ShortName = item.ShortName, Description = $"Rarity: {item.Rarity}\n\n{item.Description}" },
        },
        OverrideProperties = new TemplateItemProperties
        {
            Prefab = new Prefab { Path = item.Bundle, Rcid = "" },
            BackgroundColor = "red",
            RarityPvE = "Superrare",
            Width = Math.Clamp(item.Width, 1, 5),
            Height = Math.Clamp(item.Height, 1, 5),
            Weight = Math.Max(0, item.WeightKg),
            CanSellOnRagfair = true,
            ExaminedByDefault = false,
            ExamineExperience = 100,
            LootExperience = 100,
        },
    };

    private RedConfig ReadConfig(string folder)
    {
        try
        {
            var config = JsonSerializer.Deserialize<RedConfig>(File.ReadAllText(System.IO.Path.Combine(folder, "config.json")), Json) ?? new RedConfig();
            return config with
            {
                ContainerChancePercent = Math.Clamp(config.ContainerChancePercent, 0, 95),
                LooseChancePercent = Math.Clamp(config.LooseChancePercent, 0, 95),
                TechMaps = config.TechMaps ?? [],
                DocumentContainerChancePercent = Math.Clamp(config.DocumentContainerChancePercent, 0, 95),
                DocumentLooseChancePercent = Math.Clamp(config.DocumentLooseChancePercent, 0, 95),
                MedicalContainerChancePercent = Math.Clamp(config.MedicalContainerChancePercent, 0, 95),
                MedicalLooseChancePercent = Math.Clamp(config.MedicalLooseChancePercent, 0, 95),
                RarityWeights = config.RarityWeights ?? new RedConfig().RarityWeights,
                TechContainerChancePercent = Math.Clamp(config.TechContainerChancePercent, 0, 95),
                TechLooseChancePercent = Math.Clamp(config.TechLooseChancePercent, 0, 95),
            };
        }
        catch (Exception ex)
        {
            logger.Warning($"{Tag} Could not read config.json, using defaults: {ex.Message}");
            return new RedConfig();
        }
    }
}

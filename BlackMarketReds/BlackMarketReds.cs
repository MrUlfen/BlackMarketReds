using System.Reflection;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using SPTarkov.Server.Core.Models.Enums;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;
using SPTarkov.Server.Core.Services.Modding.Custom;
using SPTarkov.Server.Web;

// SPT skips a mod class whose namespace + name is already used by another mod, so keep these names unique.
namespace BlackMarketReds;

public sealed record BlackMarketRedsMetadata : IModMetadata, IModBlazorMetadata
{
    public string ModGuid { get; init; } = "com.blackmarketreds.spt";
    public string Name { get; init; } = "BlackMarketReds";
    public string Author { get; init; } = "BlackMarketReds";
    public List<string>? Contributors { get; init; }
    public SemanticVersioning.Version Version { get; init; } = new("1.6.0");
    public SemanticVersioning.Range SptVersion { get; init; } = new("~5.0.0");
    public bool HasPrepatcher { get; init; }
    public List<string>? Incompatibilities { get; init; }
    public Dictionary<string, SemanticVersioning.Range>? ModDependencies { get; init; }
    public string? Url { get; init; }
    public string License { get; init; } = "MIT";

    // Config page in the launcher and at https://127.0.0.1:6969/black-market-reds
    public string? WWWRootUrl { get; init; }
    public string? HomePage { get; init; } = "/black-market-reds";
    public string? HomePageDescription { get; init; } = "Spawn chances, rarity, maps and items";
}

// Items must be registered before profiles load, so this runs at Preload.
[Injectable(TypePriority = OnLoadOrder.Preload + 11)]
public sealed class BlackMarketRedsMod(
    CustomItemService customItemService,
    TemplateTable templateTable,
    LocationTable locationTable,
    RedSettings settings,
    ISptLogger<BlackMarketRedsMod> logger) : IOnLoad
{
    private const string Tag = "[BlackMarketReds]";
    private static readonly MongoId Donor = ItemTpl.BARTER_GOLDEN_EGG;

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
        var items = settings.Items;

        if (!templateTable.Items.TryGetValue(Donor, out var donor))
        {
            logger.Error($"{Tag} Base item (Golden egg) not found, no items were added.");
            return;
        }

        var handbookParent = templateTable.Handbook.Items.FirstOrDefault(i => i.Id == Donor)?.ParentId.ToString()
            ?? "5b47574386f77428ca22b2f1"; // Handbook category: Valuables

        var added = 0;
        foreach (var item in items)
        {
            try
            {
                var result = customItemService.CreateItemFromClone(Describe(item, donor.Parent, handbookParent), assembly);
                if (result.Success)
                {
                    added++;
                }
                else
                {
                    logger.Error($"{Tag} {item.Name} was not added: {string.Join("; ", result.Errors ?? [])}");
                }

                if (!RedConfig.Rarities.Contains(item.Rarity, StringComparer.OrdinalIgnoreCase))
                {
                    logger.Warning($"{Tag} {item.Name} has unknown rarity \"{item.Rarity}\", so it will not spawn.");
                }
            }
            catch (Exception ex)
            {
                logger.Error($"{Tag} {item.Name} was not added: {ex.Message}");
            }
        }

        var electronics = templateTable.Items.Values.Where(i => i.Parent == RedLoot.ElectronicsParent).Select(i => i.Id).ToHashSet();
        var maps = new List<string>();

        // The settings are read each time loot is built, so changes on the config page need no restart.
        foreach (var location in locationTable.GetDictionary().Values)
        {
            if (location is null)
            {
                continue;
            }

            var map = location.Base?.Id?.ToLowerInvariant();
            if (map is not null)
            {
                maps.Add(map);
            }

            location.StaticLoot?.AddTransformer(loot =>
            {
                var config = settings.Current;
                RedLoot.AddToContainers(loot, settings.Spawning("treasure"), config.Chance(config.ContainerChancePercent), RedLoot.CanHoldJewelry);
                RedLoot.AddToContainers(loot, settings.Spawning("document"), config.Chance(config.DocumentContainerChancePercent), RedLoot.IsDocumentContainer);
                RedLoot.AddToContainers(loot, settings.Spawning("medical"), config.Chance(config.MedicalContainerChancePercent), RedLoot.IsMedicalContainer);
                if (map is not null && config.TechMaps.Contains(map))
                {
                    RedLoot.AddToContainers(loot, settings.Spawning("tech"), config.Chance(config.TechContainerChancePercent), RedLoot.IsTechContainer);
                }

                return loot;
            });
            location.LooseLoot?.AddTransformer(loot =>
            {
                var config = settings.Current;
                RedLoot.AddToLooseLoot(loot, settings.Spawning("treasure"), config.Chance(config.LooseChancePercent), RedLoot.Jewelry);
                RedLoot.AddToLooseLoot(loot, settings.Spawning("document"), config.Chance(config.DocumentLooseChancePercent), RedLoot.Intelligence);
                RedLoot.AddToLooseLoot(loot, settings.Spawning("medical"), config.Chance(config.MedicalLooseChancePercent), RedLoot.RareMedical);
                if (map is not null && config.TechMaps.Contains(map))
                {
                    RedLoot.AddToLooseLoot(loot, settings.Spawning("tech"), config.Chance(config.TechLooseChancePercent), electronics);
                }

                return loot;
            });
        }

        logger.Success($"{Tag} {added} of {items.Count} red items added. Tech items spawn on: {string.Join(", ", maps.Intersect(settings.Current.TechMaps))}.");
    }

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
}

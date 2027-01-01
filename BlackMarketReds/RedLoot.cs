using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common;
using SPTarkov.Server.Core.Models.Enums;

namespace BlackMarketReds;

public static class RedLoot
{
    public static readonly MongoId ElectronicsParent = new("57864a66245977548f04a81f");

    private static readonly HashSet<MongoId> TechContainers =
    [
        ItemTpl.LOOTCONTAINER_PC_BLOCK,
        ItemTpl.LOOTCONTAINER_TECHNICAL_SUPPLY_CRATE_5X5_2,
        ItemTpl.LOOTCONTAINER_TECHNICAL_SUPPLY_CRATE,
    ];

    private static readonly HashSet<MongoId> DocumentContainers =
    [
        new("578f87b7245977356274f2cd"), // Drawer
        new("578f8782245977354405a1e3"), // Safe
    ];

    private static readonly HashSet<MongoId> MedicalContainers =
    [
        new("5909d24f86f77466f56e6855"), // Medical bag
        new("61aa1ead84ea0800645777fd"), // Medical bag, rich
        new("6a6a5d72aea4403293078e59"), // Medical bag, lift
        new("5909d4c186f7746ad34e805a"), // Medical case
        new("5d6fe50986f77449d97f7463"), // Medical supply crate
        new("6a8d772580569cbd9a0332be"), // Medical supply crate, locked
    ];

    // Loose medical reds only spawn where one of these rarer medical items can spawn.
    public static readonly HashSet<MongoId> RareMedical =
    [
        new("5c0530ee86f774697952d952"), // LEDX
        new("5af0534a86f7743b6f354284"), // Ophthalmoscope
        new("5c052e6986f7746b207bc3c9"), // Defibrillator
        new("5b4335ba86f7744d2837a264"), // Blood set
        new("619cc01e0a7c3a1a2731940c"), // Medical tools
        new("69bb435ff609db77390b0e25"), // Aceso analyzer
    ];

    // Loose documents only spawn where an intelligence folder can spawn.
    public static readonly HashSet<MongoId> Intelligence = [new("5c12613b86f7743bbe2c3f76")];

    // Treasure reds only spawn where at least one of these can already spawn.
    public static readonly HashSet<MongoId> Jewelry =
    [
        ItemTpl.BARTER_GOLDEN_EGG,
        ItemTpl.BARTER_GOLD_SKULL_RING,
        ItemTpl.BARTER_CHAIN_WITH_PROKILL_MEDALLION,
        ItemTpl.BARTER_ROLER_SUBMARINER_GOLD_WRIST_WATCH,
        ItemTpl.BARTER_PHYSICAL_BITCOIN,
    ];

    public static bool CanHoldJewelry(MongoId container, List<ItemDistribution> items) => items.Any(i => Jewelry.Contains(i.Tpl));

    public static bool IsTechContainer(MongoId container, List<ItemDistribution> items) => TechContainers.Contains(container);

    public static bool IsDocumentContainer(MongoId container, List<ItemDistribution> items) => DocumentContainers.Contains(container);

    public static bool IsMedicalContainer(MongoId container, List<ItemDistribution> items) => MedicalContainers.Contains(container);

    /// <summary>Adds every loot group to the containers of one map.</summary>
    public static void AddAllToContainers(Dictionary<MongoId, StaticLootDetails>? loot, RedSettings settings, string? map)
    {
        var config = settings.Current;
        AddToContainers(loot, settings.Spawning("treasure"), config.Chance(config.ContainerChancePercent), CanHoldJewelry);
        AddToContainers(loot, settings.Spawning("document"), config.Chance(config.DocumentContainerChancePercent), IsDocumentContainer);
        AddToContainers(loot, settings.Spawning("medical"), config.Chance(config.MedicalContainerChancePercent), IsMedicalContainer);
        var (tech, share) = settings.SpawningTech(map);
        AddToContainers(loot, tech, config.Chance(config.TechContainerChancePercent) * share, IsTechContainer);
    }

    /// <summary>Adds every loot group to the loose loot of one map.</summary>
    public static void AddAllToLooseLoot(LooseLoot? loot, RedSettings settings, string? map, HashSet<MongoId> electronics)
    {
        var config = settings.Current;
        AddToLooseLoot(loot, settings.Spawning("treasure"), config.Chance(config.LooseChancePercent), Jewelry);
        AddToLooseLoot(loot, settings.Spawning("document"), config.Chance(config.DocumentLooseChancePercent), Intelligence);
        AddToLooseLoot(loot, settings.Spawning("medical"), config.Chance(config.MedicalLooseChancePercent), RareMedical);
        var (tech, share) = settings.SpawningTech(map);
        AddToLooseLoot(loot, tech, config.Chance(config.TechLooseChancePercent) * share, electronics);
    }

    /// <summary>Splits one combined chance between the reds, by spawn weight.</summary>
    private static double Share(double total, double chancePercent, double weight, double allWeights) =>
        total * chancePercent / (100 - chancePercent) * weight / allWeights;

    public static void AddToContainers(
        Dictionary<MongoId, StaticLootDetails>? containers,
        List<(MongoId Id, double Weight)> reds,
        double chancePercent,
        Func<MongoId, List<ItemDistribution>, bool> suits)
    {
        if (containers is null || chancePercent <= 0 || reds.Count == 0)
        {
            return;
        }

        var allWeights = reds.Sum(r => r.Weight);
        foreach (var (container, details) in containers)
        {
            var items = details?.ItemDistribution?.ToList();
            if (items is null || items.Any(i => i.Tpl == reds[0].Id) || !suits(container, items))
            {
                continue;
            }

            var total = items.Sum(i => (double)(i.RelativeProbability ?? 0));
            items.AddRange(reds.Select(r => new ItemDistribution
            {
                Tpl = r.Id,
                RelativeProbability = (float)Share(total, chancePercent, r.Weight, allWeights),
            }));
            details!.ItemDistribution = items;
        }
    }

    public static void AddToLooseLoot(
        LooseLoot? loot, List<(MongoId Id, double Weight)> reds, double chancePercent, HashSet<MongoId> neighbours)
    {
        if (loot?.Spawnpoints is null || chancePercent <= 0 || reds.Count == 0)
        {
            return;
        }

        var allWeights = reds.Sum(r => r.Weight);
        foreach (var point in loot.Spawnpoints)
        {
            var items = point?.Template?.Items?.ToList();
            var weights = point?.ItemDistribution?.ToList();
            if (items is null || weights is null || items.Any(i => i.Template == reds[0].Id))
            {
                continue;
            }

            var spot = items.FirstOrDefault(i => neighbours.Contains(i.Template) && i.ComposedKey is not null);
            var total = weights.Sum(w => w.RelativeProbability ?? 0);
            if (spot is null || total <= 0)
            {
                continue;
            }

            foreach (var red in reds)
            {
                var key = $"blackmarketreds_{red.Id}";
                items.Add(new SptLootItem
                {
                    Id = new MongoId(),
                    Template = red.Id,
                    ComposedKey = key,
                    ParentId = spot.ParentId,
                    SlotId = spot.SlotId,
                });
                weights.Add(new LooseLootItemDistribution
                {
                    ComposedKey = new ComposedKey { Key = key },
                    RelativeProbability = Share(total, chancePercent, red.Weight, allWeights),
                });
            }

            point!.Template!.Items = items;
            point.ItemDistribution = weights;
        }
    }
}

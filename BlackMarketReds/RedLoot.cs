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

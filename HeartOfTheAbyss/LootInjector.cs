using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common;
using SPTarkov.Server.Core.Models.Enums;

namespace HeartOfTheAbyss;

public static class LootInjector
{
    // The item only spawns where at least one of these can already spawn.
    private static readonly HashSet<MongoId> Jewelry =
    [
        ItemTpl.BARTER_GOLDEN_EGG,
        ItemTpl.BARTER_GOLD_SKULL_RING,
        ItemTpl.BARTER_CHAIN_WITH_PROKILL_MEDALLION,
        ItemTpl.BARTER_ROLER_SUBMARINER_GOLD_WRIST_WATCH,
        ItemTpl.BARTER_PHYSICAL_BITCOIN,
    ];

    /// <summary>Weight that gives an extra entry the wanted chance against the existing total.</summary>
    private static double WeightFor(double total, double chancePercent) => total * chancePercent / (100 - chancePercent);

    public static int AddToContainers(Dictionary<MongoId, StaticLootDetails>? containers, MongoId itemId, double chancePercent)
    {
        if (containers is null || chancePercent <= 0)
        {
            return 0;
        }

        var changed = 0;
        foreach (var details in containers.Values)
        {
            var items = details?.ItemDistribution?.ToList();
            if (items is null || items.Any(i => i.Tpl == itemId) || !items.Any(i => Jewelry.Contains(i.Tpl)))
            {
                continue;
            }

            var total = items.Sum(i => (double)(i.RelativeProbability ?? 0));
            if (total <= 0)
            {
                continue;
            }

            items.Add(new ItemDistribution { Tpl = itemId, RelativeProbability = (float)WeightFor(total, chancePercent) });
            details!.ItemDistribution = items;
            changed++;
        }

        return changed;
    }

    public static int AddToLooseLoot(LooseLoot? loot, MongoId itemId, double chancePercent)
    {
        if (loot?.Spawnpoints is null || chancePercent <= 0)
        {
            return 0;
        }

        var changed = 0;
        foreach (var point in loot.Spawnpoints)
        {
            var items = point?.Template?.Items?.ToList();
            var weights = point?.ItemDistribution?.ToList();
            if (items is null || weights is null || items.Any(i => i.Template == itemId))
            {
                continue;
            }

            var donor = items.FirstOrDefault(i => Jewelry.Contains(i.Template) && i.ComposedKey is not null);
            var total = weights.Sum(w => w.RelativeProbability ?? 0);
            if (donor is null || total <= 0)
            {
                continue;
            }

            var key = $"heartoftheabyss_{itemId}";
            items.Add(new SptLootItem
            {
                Id = new MongoId(),
                Template = itemId,
                ComposedKey = key,
                ParentId = donor.ParentId,
                SlotId = donor.SlotId,
            });
            weights.Add(new LooseLootItemDistribution
            {
                ComposedKey = new ComposedKey { Key = key },
                RelativeProbability = WeightFor(total, chancePercent),
            });
            point!.Template!.Items = items;
            point.ItemDistribution = weights;
            changed++;
        }

        return changed;
    }
}

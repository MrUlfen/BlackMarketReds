using System.Reflection;
using System.Text.Json;
using System.Text.Json.Nodes;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.Helpers.Server;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace BlackMarketReds;

public sealed record RedConfig
{
    public static readonly string[] Rarities = ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythical"];

    public bool Enabled { get; init; } = true;
    public double SpawnMultiplier { get; init; } = 1.0;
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
        ["Common"] = 100, ["Uncommon"] = 50, ["Rare"] = 20, ["Epic"] = 8, ["Legendary"] = 4, ["Mythical"] = 2,
    };

    /// <summary>Ids of reds that exist but never spawn.</summary>
    public List<string> DisabledItems { get; init; } = [];

    public double Weight(string rarity) =>
        RarityWeights.FirstOrDefault(w => string.Equals(w.Key, rarity, StringComparison.OrdinalIgnoreCase)).Value;

    /// <summary>Takes tiers that are missing here from other settings, so files from before a tier existed keep working.</summary>
    public RedConfig WithMissingTiers(RedConfig other)
    {
        var weights = new Dictionary<string, double>(RarityWeights ?? [], StringComparer.OrdinalIgnoreCase);
        foreach (var rarity in Rarities)
        {
            weights.TryAdd(rarity, other.Weight(rarity));
        }

        return this with { RarityWeights = weights };
    }

    /// <summary>A chance from the config with the master switch and the multiplier applied.</summary>
    public double Chance(double percent) => Enabled ? Math.Clamp(percent * SpawnMultiplier, 0, 95) : 0;

    public RedConfig Cleaned()
    {
        static double Percent(double value) => double.IsFinite(value) ? Math.Clamp(value, 0, 95) : 0;
        var weights = new Dictionary<string, double>();
        foreach (var rarity in Rarities)
        {
            var weight = Weight(rarity);
            weights[rarity] = double.IsFinite(weight) ? Math.Clamp(weight, 0, 100000) : 0;
        }

        return this with
        {
            SpawnMultiplier = double.IsFinite(SpawnMultiplier) ? Math.Clamp(SpawnMultiplier, 0, 100) : 1,
            ContainerChancePercent = Percent(ContainerChancePercent),
            LooseChancePercent = Percent(LooseChancePercent),
            TechContainerChancePercent = Percent(TechContainerChancePercent),
            TechLooseChancePercent = Percent(TechLooseChancePercent),
            DocumentContainerChancePercent = Percent(DocumentContainerChancePercent),
            DocumentLooseChancePercent = Percent(DocumentLooseChancePercent),
            MedicalContainerChancePercent = Percent(MedicalContainerChancePercent),
            MedicalLooseChancePercent = Percent(MedicalLooseChancePercent),
            RarityWeights = weights,
            TechMaps = (TechMaps ?? []).Where(m => !string.IsNullOrWhiteSpace(m)).Select(m => m.ToLowerInvariant()).Distinct().Order().ToList(),
            DisabledItems = (DisabledItems ?? []).Where(i => !string.IsNullOrWhiteSpace(i)).Distinct().Order().ToList(),
        };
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

    /// <summary>
    /// Maps where this item also spawns when its group does not, and how its weight is scaled there.
    /// Big maps have more loot spots, so a lower number keeps the item equally rare.
    /// </summary>
    public Dictionary<string, double> ExtraMaps { get; init; } = [];

    /// <summary>File name of the picture on the config page.</summary>
    public string Picture => System.IO.Path.GetFileNameWithoutExtension(Bundle).Replace("item_red_", "") + ".webp";
}

/// <summary>
/// Reads config.json, puts the changes from config.user.json on top, and saves only those changes.
/// config.json itself is never written, so an update of the mod does not undo the player's settings.
/// </summary>
[Injectable(InjectionType.Singleton)]
public sealed class RedSettings(ModHelper modHelper, LocationTable locationTable, ISptLogger<RedSettings> logger)
{
    public const string UserFile = "config.user.json";
    private const string Tag = "[BlackMarketReds]";

    private static readonly JsonSerializerOptions Json = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        PropertyNameCaseInsensitive = true,
        ReadCommentHandling = JsonCommentHandling.Skip,
        AllowTrailingCommas = true,
        WriteIndented = true,
    };

    private readonly Lock _lock = new();
    private RedConfig? _defaults;
    private RedConfig? _current;
    private List<RedItem>? _items;

    private string Folder => field ??= modHelper.GetAbsolutePathToModFolder(Assembly.GetExecutingAssembly());

    /// <summary>The settings in config.json, without the player's changes.</summary>
    public RedConfig Defaults { get { lock (_lock) { return _defaults ??= ReadDefaults(); } } }

    public RedConfig Current { get { lock (_lock) { return _current ??= ReadCurrent(); } } }

    public IReadOnlyList<RedItem> Items
    {
        get
        {
            lock (_lock)
            {
                return _items ??= JsonSerializer.Deserialize<List<RedItem>>(File.ReadAllText(System.IO.Path.Combine(Folder, "items.json")), Json) ?? [];
            }
        }
    }

    /// <summary>Ids of the maps this server has loot for.</summary>
    public List<string> Maps => locationTable.GetDictionary().Values
        .Where(l => l?.Base?.Id is not null && (l.StaticLoot is not null || l.LooseLoot is not null))
        .Select(l => l!.Base!.Id!.ToLowerInvariant()).Distinct().ToList();

    /// <summary>The reds of one loot group that may spawn now, with their weights.</summary>
    public List<(MongoId Id, double Weight)> Spawning(string category)
    {
        var config = Current;
        var off = config.DisabledItems.ToHashSet(StringComparer.OrdinalIgnoreCase);
        return Items
            .Where(i => string.Equals(i.Category, category, StringComparison.OrdinalIgnoreCase) && !off.Contains(i.Id))
            .Select(i => (new MongoId(i.Id), config.Weight(i.Rarity)))
            .Where(i => i.Item2 > 0)
            .ToList();
    }

    /// <summary>The tech reds for one map, and the share of the tech chance that they get there.</summary>
    public (List<(MongoId Id, double Weight)> Reds, double Share) SpawningTech(string? map)
    {
        var all = Spawning("tech");
        var total = all.Sum(r => r.Weight);
        if (map is null || total <= 0)
        {
            return ([], 0);
        }

        var factors = Items.Where(i => i.ExtraMaps.ContainsKey(map)).ToDictionary(i => new MongoId(i.Id), i => Math.Max(0, i.ExtraMaps[map]));
        var techMap = Current.TechMaps.Contains(map);
        var reds = all
            .Where(r => techMap || factors.ContainsKey(r.Id))
            .Select(r => (r.Id, Weight: r.Weight * factors.GetValueOrDefault(r.Id, 1)))
            .Where(r => r.Weight > 0)
            .ToList();
        return (reds, Math.Min(1, reds.Sum(r => r.Weight) / total));
    }

    /// <summary>Saves the settings and uses them for every raid that is loaded from now on.</summary>
    public void Save(RedConfig config)
    {
        lock (_lock)
        {
            config = config.Cleaned();
            var defaults = JsonSerializer.SerializeToNode(_defaults ??= ReadDefaults(), Json)!.AsObject();
            var changes = new JsonObject();
            foreach (var (key, value) in JsonSerializer.SerializeToNode(config, Json)!.AsObject())
            {
                if (!JsonNode.DeepEquals(value, defaults[key]))
                {
                    changes[key] = value?.DeepClone();
                }
            }

            var path = System.IO.Path.Combine(Folder, UserFile);
            if (changes.Count == 0)
            {
                File.Delete(path);
            }
            else
            {
                File.WriteAllText(path + ".tmp", changes.ToJsonString(Json));
                File.Move(path + ".tmp", path, true);
            }

            _current = config;
        }

        // Drop loot the server already prepared, so the next raid is built with the new settings.
        foreach (var location in locationTable.GetDictionary().Values)
        {
            location?.StaticLoot?.Clear();
            location?.LooseLoot?.Clear();
        }

        logger.Info($"{Tag} Settings saved. They are used from the next raid.");
    }

    private RedConfig ReadDefaults()
    {
        try
        {
            return (JsonSerializer.Deserialize<RedConfig>(File.ReadAllText(System.IO.Path.Combine(Folder, "config.json")), Json) ?? new RedConfig()).WithMissingTiers(new RedConfig()).Cleaned();
        }
        catch (Exception ex)
        {
            logger.Warning($"{Tag} Could not read config.json, using defaults: {ex.Message}");
            return new RedConfig().Cleaned();
        }
    }

    private RedConfig ReadCurrent()
    {
        var defaults = _defaults ??= ReadDefaults();
        var path = System.IO.Path.Combine(Folder, UserFile);
        if (!File.Exists(path))
        {
            return defaults;
        }

        try
        {
            var merged = JsonSerializer.SerializeToNode(defaults, Json)!.AsObject();
            var options = new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true };
            foreach (var (key, value) in JsonNode.Parse(File.ReadAllText(path), null, options)!.AsObject())
            {
                merged[key] = value?.DeepClone();
            }

            return (merged.Deserialize<RedConfig>(Json) ?? defaults).WithMissingTiers(defaults).Cleaned();
        }
        catch (Exception ex)
        {
            logger.Warning($"{Tag} Could not read {UserFile}, so its changes are not used: {ex.Message}");
            return defaults;
        }
    }
}

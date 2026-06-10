"""Wave planning: group orders with high SKU overlap into waves."""
from collections import defaultdict


def plan_waves(orders_with_skus, max_orders_per_wave, max_skus_per_wave):
    """
    Greedy clustering that maximizes SKU sharing within each wave.

    orders_with_skus: list of {"order_id": int, "order_code": str, "sku_ids": set}
    Returns: list of waves, each is {"order_ids": [], "order_codes": [], "sku_set": set}
    """
    unassigned = list(range(len(orders_with_skus)))
    waves = []

    while unassigned:
        seed_idx = _pick_seed(orders_with_skus, unassigned)
        wave_orders = [seed_idx]
        wave_skus = set(orders_with_skus[seed_idx]["sku_ids"])
        unassigned.remove(seed_idx)

        changed = True
        while changed and len(wave_orders) < max_orders_per_wave:
            changed = False
            best_idx = -1
            best_cost = float("inf")

            for idx in unassigned:
                new_skus = orders_with_skus[idx]["sku_ids"] - wave_skus
                merged_count = len(wave_skus) + len(new_skus)
                if merged_count > max_skus_per_wave:
                    continue
                cost = len(new_skus)
                if cost < best_cost:
                    best_cost = cost
                    best_idx = idx

            if best_idx >= 0:
                wave_orders.append(best_idx)
                wave_skus |= orders_with_skus[best_idx]["sku_ids"]
                unassigned.remove(best_idx)
                changed = True

        waves.append({
            "order_ids": [orders_with_skus[i]["order_id"] for i in wave_orders],
            "order_codes": [orders_with_skus[i]["order_code"] for i in wave_orders],
            "sku_set": wave_skus,
            "total_orders": len(wave_orders),
            "total_skus": len(wave_skus),
        })

    return waves


def _pick_seed(orders_with_skus, unassigned):
    """Pick the order with most total overlap with other unassigned orders."""
    best_idx = unassigned[0]
    best_overlap = -1

    sku_freq = defaultdict(int)
    for idx in unassigned:
        for sku in orders_with_skus[idx]["sku_ids"]:
            sku_freq[sku] += 1

    for idx in unassigned:
        overlap = sum(sku_freq[sku] - 1 for sku in orders_with_skus[idx]["sku_ids"])
        if overlap > best_overlap:
            best_overlap = overlap
            best_idx = idx

    return best_idx

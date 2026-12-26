import math


def erlang_b(A, N):
    """Probabilité de blocage pour A Erlangs et N canaux."""
    b = 1.0
    for n in range(1, N + 1):
        b = A * b / (n + A * b)
    return b


def erlang_capacity(N, gos):
    """Trafic max (Erl) acceptable avec N canaux pour un GoS donné."""
    if N <= 0:
        return 0.0
    lo, hi = 0.0, 3.0 * N + 10
    for _ in range(100):
        mid = (lo + hi) / 2
        if erlang_b(mid, N) > gos:
            hi = mid
        else:
            lo = mid
    return lo


def channels_needed(A, gos):
    """Nombre minimal de canaux pour écouler A Erlangs avec le GoS voulu."""
    N = 0
    while erlang_b(A, N) > gos:
        N += 1
    return N


def link_budget(p):
    """Retourne (mapl_ul, mapl_dl, mapl) en dB."""
    marges = p["marge_fading"] + p["marge_penetration"] + p["marge_interf"]
    ul = (p["p_ms"] + p["g_ms"] - p["perte_corps"] + p["g_bts"]
          - p["perte_feeder"] + p["gain_div"] - p["sens_bts"] - marges)
    dl = (p["p_bts"] - p["perte_combineur"] - p["perte_feeder"] + p["g_bts"]
          - p["perte_corps"] + p["g_ms"] - p["sens_ms"] - marges)
    return ul, dl, min(ul, dl)


def hata_coeffs(f, hb, hm, zone, grande_ville=False):
    """Retourne (A, B) tels que L = A + B*log10(d), d en km."""
    lf, lhb = math.log10(f), math.log10(hb)
    a_hm = (1.1 * lf - 0.7) * hm - (1.56 * lf - 0.8)
    if f <= 1500:   # Okumura-Hata (GSM 900)
        A = 69.55 + 26.16 * lf - 13.82 * lhb - a_hm
    else:           # COST 231-Hata (GSM 1800)
        A = 46.3 + 33.9 * lf - 13.82 * lhb - a_hm + (3 if grande_ville else 0)
    B = 44.9 - 6.55 * lhb
    if zone == "Suburbain":
        A -= 2 * (math.log10(f / 28)) ** 2 + 5.4
    elif zone == "Rural":
        A -= 4.78 * lf ** 2 - 18.33 * lf + 40.94
    return A, B


def cell_radius(mapl, f, hb, hm, zone, grande_ville=False):
    A, B = hata_coeffs(f, hb, hm, zone, grande_ville)
    return 10 ** ((mapl - A) / B)


def tch_per_sector(n_trx, n_sdcch=1):
    """8 TS par TRX, 1 TS BCCH, n_sdcch TS de signalisation."""
    return max(0, 8 * n_trx - 1 - n_sdcch)


def dimension(p):
    """Calcul complet. p est un dictionnaire de paramètres."""
    r = {}
    # --- Couverture ---
    r["mapl_ul"], r["mapl_dl"], r["mapl"] = link_budget(p)
    r["rayon_km"] = cell_radius(r["mapl"], p["freq"], p["h_bts"],
                                p["h_ms"], p["zone"], p["grande_ville"])
    k = 1.95 if p["secteurs"] == 3 else 2.6
    r["surface_site"] = k * r["rayon_km"] ** 2
    r["sites_couv"] = math.ceil(p["surface"] / r["surface_site"])

    # --- Capacité ---
    r["abonnes"] = int(p["population"] * p["penetration"])
    r["trafic_total"] = r["abonnes"] * p["trafic_abonne"]       # Erl
    r["porteuses_dispo"] = int(p["bande_mhz"] / 0.2) - 1
    r["porteuses_secteur"] = max(1, r["porteuses_dispo"] // p["K"])
    r["tch_max"] = tch_per_sector(r["porteuses_secteur"], p["n_sdcch"])
    r["erl_secteur_max"] = erlang_capacity(r["tch_max"], p["gos"])
    r["sites_cap"] = math.ceil(
        r["trafic_total"] / (p["secteurs"] * r["erl_secteur_max"]))

    # --- Résultat final ---
    r["sites"] = max(r["sites_couv"], r["sites_cap"])
    r["limitation"] = ("Couverture" if r["sites_couv"] >= r["sites_cap"]
                       else "Capacité")
    r["erl_secteur_req"] = r["trafic_total"] / (r["sites"] * p["secteurs"])
    r["tch_req"] = channels_needed(r["erl_secteur_req"], p["gos"])
    r["trx_secteur"] = max(1, math.ceil((r["tch_req"] + 1 + p["n_sdcch"]) / 8))
    r["trx_total"] = r["trx_secteur"] * p["secteurs"] * r["sites"]
    return r
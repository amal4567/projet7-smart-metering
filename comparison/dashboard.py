"""Tableau de bord autonome et figures réutilisables dans le rapport."""
import base64
import math


def fr(value, digits=2):
    return "—" if value is None else f"{value:.{digits}f}".replace(".", ",")


def render(out, rows, metrics):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    blue, teal, orange = "#193655", "#027a74", "#c14417"
    hours = list(range(24))
    pictures = []
    for name in ["moyennes", "pics"]:
        fig, ax = plt.subplots(figsize=(10, 3.1), layout="constrained")
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#dfe7ee")
        ax.set_axisbelow(True)
        ax.tick_params(length=0, labelcolor=blue, pad=6)
        ax.set_xticks(hours, [f"{h:02}" for h in hours])
        ax.set_xlim(-0.6, 23.6)
        ax.set_ylabel("Puissance (kW)", color=blue)
        ax.set_xlabel("Heure de la mesure", color=blue)
        if name == "moyennes":
            ax.plot(hours, [r["batch_kw"] for r in rows], lw=2.8, color=blue, label="Batch")
            ax.scatter(hours, [r["flink_kw"] for r in rows], color=teal, s=44,
                       zorder=3, edgecolors="white", label="Flink")
            ax.set_ylim(bottom=0)
        else:
            vals = [r["max_flink_kw"] if r["max_flink_kw"] is not None else math.nan
                    for r in rows]
            ax.bar(hours, vals, color=[orange if v >= 5 else "#90b1c9" for v in vals])
            ax.axhline(5, color=orange, linestyle="--", label="Seuil de 5 kW")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.17), ncol=2, frameon=False)
        path = out / (name + ".png")
        fig.savefig(path, dpi=150)
        plt.close(fig)
        pictures.append(base64.b64encode(path.read_bytes()).decode())

    body = ""
    for h, r in enumerate(rows):
        flag = "oui" if r["pic"] else "non" if r["pic"] is False else "—"
        body += f"""<tr data-pic="{flag}"><th>{h:02} h</th>
        <td>{r['n_batch'] or '—'} / {r['n_flink'] or '—'}</td>
        <td>{fr(r['batch_kw'],4)}</td><td>{fr(r['flink_kw'],6)}</td>
        <td>{fr(r['ecart_kw'],7)}</td><td>{fr(r['max_flink_kw'],3)}</td>
        <td>{flag}</td><td>{fr(r['latence_ms'])}</td><td>{r['statut']}</td></tr>"""
    lag = metrics["offsets"][-1]["lag"]
    html = f"""<!doctype html><html lang="fr"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Compteur électrique du 17 décembre 2006</title>
    <style>
    *{{box-sizing:border-box}}body{{margin:0;background:#f1f5f8;color:{blue};font:16px/1.5 'Segoe UI',sans-serif}}
    main{{max-width:1050px;margin:auto;padding:3%}}header{{color:{teal};font-weight:700}}
    h1{{line-height:1.12;font-size:clamp(28px,4vw,43px);margin:10px 0}}
    section{{background:white;border-radius:12px;margin:20px 0;padding:2%}}
    h2{{margin:0 0 8px;font-size:21px}}img{{width:100%;display:block}}
    aside{{display:flex;flex-wrap:wrap;gap:18px;justify-content:space-between}}
    b{{display:block;font-size:26px;color:{teal}}}
    table{{border-collapse:collapse;width:100%;text-align:right;font-size:14px;font-variant-numeric:tabular-nums}}
    th,td{{padding:8px;border-bottom:1px solid #dee7ed}}thead{{background:{blue};color:white}}
    tr[data-pic=oui] td:nth-child(7){{color:{orange};font-weight:bold}}
    .filtre tr[data-pic=non]{{display:none}}label{{display:block;margin:10px 0}}
    small{{color:#4c6074}}a{{color:{teal}}}@media print{{section{{break-inside:avoid}}}}
    </style><main><header>PROJET 7 &nbsp; / &nbsp; HAJAR &nbsp; / &nbsp; 17 DÉCEMBRE 2006</header>
    <h1>Puissance électrique du foyer</h1>
    <p>Le batch et Flink concordent sur <strong>{metrics['heures_conformes']} heures sur 24</strong>.
    Le maximum horaire atteint au moins 5 kW pendant {metrics['heures_pic']} heures selon le batch.</p>
    <section><aside><div>Écart maximal des moyennes<b>{fr(metrics['ecart_max_kw'],7)} kW</b></div>
    <div>Débit d’envoi<b>{fr(metrics['messages_s'],1)} msg/s</b></div>
    <div>Latence médiane<b>{fr(metrics['latence_mediane_ms'],1)} ms</b></div>
    <div>Lag final<b>{lag} msg</b></div></aside></section>
    <section><h2>Moyennes horaires</h2><img src="data:image/png;base64,{pictures[0]}" alt="Courbe du batch et points Flink, valeurs dans le tableau"></section>
    <section><h2>Maximum par heure selon Flink</h2><img src="data:image/png;base64,{pictures[1]}" alt="Les barres orange signalent les heures de pic"></section>
    <section style="overflow:auto"><h2>Résultats horaires en kW</h2>
    <label><input type="checkbox" onchange="document.querySelector('table').classList.toggle('filtre',this.checked)"> Afficher uniquement les heures avec pic dans le batch</label>
    <table><thead><tr><th>Heure</th><th>N batch / Flink</th><th>Batch</th><th>Flink</th><th>Écart absolu</th><th>Max Flink</th><th>Pic</th><th>Latence (ms)</th><th>État</th></tr></thead>
    <tbody>{body}</tbody></table></section>
    <p>Le batch arrondit à quatre décimales. La tolérance vaut 0,00005 kW. Chaque heure doit contenir 60 mesures dans chaque traitement.</p>
    <p>Le producteur envoie {metrics['messages']} messages en {fr(metrics['duree_envoi_s'],3)} s, dont deux du lendemain pour fermer la dernière fenêtre.
    La latence va de l’envoi de la première mesure qui permet de fermer une fenêtre à la lecture de son résultat. Le lag final mesure les messages restant à valider par Flink.</p>
    <small>Rejeu local accéléré. Données de G. Hébrail et A. Bérard,
    <a href="https://doi.org/10.24432/C58K54">UCI</a>, sous licence CC BY 4.0.</small></main></html>"""
    (out / "dashboard.html").write_text(html, encoding="utf-8")

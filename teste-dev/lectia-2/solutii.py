"""Soluțiile de referință pentru camara.py și compunerea lor în șablon."""

import re
from pathlib import Path

SABLON = Path(__file__).resolve().parents[2] / "lectia-2" / "pachet" / "camara_sablon.py"

SOLUTII = {
    "rezultat_lunar": {
        "doc": '    """Contribuția lunii minus costurile fixe, rotunjită la 2 zecimale."""',
        "corp": (
            '    luna_aleasa = df[df["luna"] == luna]\n'
            '    return round(luna_aleasa["contributie"].sum() - COSTURI_FIXE_LUNA, 2)'
        ),
    },
    "venit_pe_canal": {
        "doc": '    """Venitul fiecărui canal într-o lună, de la cel mai mare la cel mai mic."""',
        "corp": (
            '    luna_aleasa = df[df["luna"] == luna]\n'
            '    return luna_aleasa.groupby("canal")["venit"].sum().sort_values(ascending=False)'
        ),
    },
    "rata_conversie": {
        "doc": '    """Comenzi la 100 de vizite pentru un canal, opțional pe o lună."""',
        "corp": (
            '    canale = sorted(df["canal"].unique())\n'
            '    if canal not in canale:\n'
            '        raise ValueError(f"Canal necunoscut: {canal!r}. Canale valide: {\', \'.join(canale)}")\n'
            '    selectie = df[df["canal"] == canal]\n'
            '    if luna is not None:\n'
            '        selectie = selectie[selectie["luna"] == luna]\n'
            '    return round(selectie["comenzi"].sum() / selectie["vizite"].sum() * 100, 2)'
        ),
    },
    "grafic_canale": {
        "doc": '    """Grafic cu bare: venitul pe canal într-o lună."""',
        "corp": (
            '    venit = venit_pe_canal(df, luna)\n'
            '    fig, ax = plt.subplots()\n'
            '    ax.bar(venit.index, venit.values)\n'
            '    ax.set_ylim(bottom=0)\n'
            '    ax.set_title(f"Venit pe canal, {luna}")\n'
            '    ax.set_ylabel("Venit (lei)")\n'
            '    if cale is not None:\n'
            '        fig.savefig(cale)\n'
            '    return fig'
        ),
    },
}


def compune(solutii):
    """Textul lui camara.py: conținutul dintre marcaje e înlocuit, marcajele rămân."""
    text = SABLON.read_text(encoding="utf-8")
    for nume, bucati in solutii.items():
        for fel in ("doc", "corp"):
            model = re.compile(
                rf"(^    # >>> {fel}:{nume}\n)(.*?)(^    # <<< {fel}:{nume}$)",
                re.DOTALL | re.MULTILINE,
            )
            text, n = model.subn(
                lambda m: m.group(1) + bucati[fel] + "\n" + m.group(3), text
            )
            assert n == 1, f"marcaj {fel}:{nume} negăsit"
    return text

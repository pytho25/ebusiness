"""Cămara de la Dunăre: funcțiile pe care le scrii în Lecția 2."""

import matplotlib.pyplot as plt
import pandas as pd

from _lectie import unealta

COSTURI_FIXE_LUNA = 10_000


def incarca(cale="date/camara_saptamanal.csv"):
    """Citește datele săptămânale într-un DataFrame."""
    return pd.read_csv(cale)


@unealta
def rezultat_lunar(df, luna):
    # >>> doc:rezultat_lunar
    """Contribuția lunii minus costurile fixe, rotunjită la 2 zecimale."""
    # <<< doc:rezultat_lunar
    # >>> corp:rezultat_lunar
    raise NotImplementedError("rezultat_lunar nu este terminată")
    # <<< corp:rezultat_lunar


@unealta
def venit_pe_canal(df, luna):
    # >>> doc:venit_pe_canal
    """Venitul fiecărui canal într-o lună, de la cel mai mare la cel mai mic."""
    # <<< doc:venit_pe_canal
    # >>> corp:venit_pe_canal
    raise NotImplementedError("venit_pe_canal nu este terminată")
    # <<< corp:venit_pe_canal


@unealta
def rata_conversie(df, canal, luna=None):
    # >>> doc:rata_conversie
    """Comenzi la 100 de vizite pentru un canal, opțional pe o lună."""
    # <<< doc:rata_conversie
    # >>> corp:rata_conversie
    raise NotImplementedError("rata_conversie nu este terminată")
    # <<< corp:rata_conversie


@unealta
def grafic_canale(df, luna, cale=None):
    # >>> doc:grafic_canale
    """Grafic cu bare: venitul pe canal într-o lună."""
    # <<< doc:grafic_canale
    # >>> corp:grafic_canale
    raise NotImplementedError("grafic_canale nu este terminată")
    # <<< corp:grafic_canale

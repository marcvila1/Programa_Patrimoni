#!/usr/bin/env python3
"""
Afegeix la classificació d'equipaments (Àmbit › Element › Tipus) al patrimoni.

  1. Escriu el catàleg a data/catalegs.json  (clau «equipaments»).
  2. Afegeix el camp «equipament» {ambit, element, tipus} a tots els elements de data/elements.json.
     Només s'omple en els casos que no admeten dubte (vegeu PROPOSTA_INICIAL); la resta queda a null
     perquè la persona responsable la classifiqui des del programa.

És una operació de càrrega inicial i es pot tornar a executar: no sobreescriu cap valor ja omplert.

Ús:  python3 scripts/afegeix_equipaments.py [carpeta data]
"""
import json, sys, pathlib

DATA = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / 'data')

# Classificació del document «cat.pdf». Els valors ratllats al document (casa forestal, casetó, magatzem dins d'Edificació
# i «mirador» dins de Punt de guaita) no hi són. Les dues files en vermell d'«Altres» (plantació de marihuana i gestió de
# deixalles i runes) formen el nou àmbit «Deixalles».
E = lambda nom, *tipus, manual=False: {'nom': nom, **({'tipus': list(tipus)} if tipus else {}), **({'manual': True} if manual else {})}
CATALEG = [
    ('Accessos', [E('Camí asfaltat'), E('Cadenats i portalleres'), E('Senders'), E('Camí de terra')]),
    ('Altres', [E('Altres', manual=True)]),
    ('Deixalles', [E('Plantació de marihuana'), E('Gestió de deixalles i runes')]),
    ('Element interès cultural', [E('Far'), E('Ermita'), E('Altre element interès cultural'), E('Font interès cultural')]),
    ('Equipament', [
        E('Centre de recepció de visitants'),
        E("Centre d'educació ambiental (ecomuseu, aula de natura, centre interpretació, museu)",
          "Sala d'exposicions", 'Sala cultural', "Camp d'aprenentatge", 'Aula de natura', 'Ecomuseu', "Centre d'interpretació",
          'Centre de documentació', 'Museu', 'Jardí botànic'),
        E('Centres de fauna i flora (viver, centre de reproducció, estació biològica)',
          'Centre de fauna', 'Centre de flora', 'Centre de reproducció', 'Viver', 'Estació biològica', 'Centre piscícola'),
        E('Comptador de vehicles o persones'), E("Control d'accés"), E('Casa forestal'), E('Magatzem'), E('Itineraris'),
        E('Edificació (barraca, mas, caseta, borda, etc)',
          'Caseta', 'Barraca', 'Bunquer', 'Cabana', 'Casa', 'Corral', 'Mas', 'Xalet', 'Residència'),
        E('Oficina de turisme'), E("Punt d'informació"), E("Seu de l'ENPE"), E('Àrea de lleure'), E('Font equipament'), E('Aparcament'),
        E('Allotjament (refugi, alberg, campament, casa de colònies)',
          'Refugi recerca', 'Refugi lliure', 'Refugi treballadors', 'Casa de colònies', 'Alberg', 'Refugi guardat'),
        E('Estació meteorològica'), E('Mirador'), E("Àrea d'acampada"), E('Àrea interpretativa'),
        E('Punt de guaita (torre de guaita, aguait, observatori)', 'Observatori', 'Torre de guaita', 'Vista', 'Aguait'),
    ]),
    ('Estudis i seguiment', [E('Cens'), E('Seguiment i suport'), E('Inventari')]),
    ('Formació', []),
    ('Informació', [E('Informació'), E('Fulletons')]),
    ('Infraestructura prevenció i extinció incendis', [E('Bassa incendis'), E('Franja'), E('Pista')]),
    ('Infraestructura hídrica', [E('Pous'), E('Bassa'), E('Sistemes de bombeig'), E('Canals i sèquies'), E('Regs'), E('Malecons'), E('Font'), E('Comportes')]),
    ('Infraestructura ramadera', [E('Bassa ramadera'), E('Pas canadenc'), E('Tanca ramadera'), E('Portera'), E('Abeurador')]),
    ('Maquinaria i vehicles', []),
    ('Millora hàbitats, fauna i flora', [E('Flora'), E('Fauna'), E('Hàbitat'), E('Arbre monumental'), E('Tanca protecció')]),
    ('Reunió', []),
    ('Senyalització', [E('Direccional'), E('Faristol'), E('Pivot'), E('Informació (Pautes, cartellera...)'), E('Altres')]),
    ('Ús públic', [E('Fires'), E('Actes del Parc'), E("Activitats d'Educació Ambiental")]),
]
CAT_JSON = [{'ambit': a, 'elements': els} for a, els in CATALEG]

EQ = 'Equipament'
EDIF = 'Edificació (barraca, mas, caseta, borda, etc)'
CEA = "Centre d'educació ambiental (ecomuseu, aula de natura, centre interpretació, museu)"
GUAITA = 'Punt de guaita (torre de guaita, aguait, observatori)'
# Tipus d'element existent → (àmbit, element, tipus). Només els casos clars.
PROPOSTA_INICIAL = {
    "Zona d'aparcament": (EQ, 'Aparcament', None),
    'Zona de lleure': (EQ, 'Àrea de lleure', None),
    "Zona d'acampada": (EQ, "Àrea d'acampada", None),
    "Àrea interpretativa a l'aire lliure": (EQ, 'Àrea interpretativa', None),
    'Mirador': (EQ, 'Mirador', None),
    'Mirador astronòmic': (EQ, 'Mirador', None),
    'Observatori': (EQ, GUAITA, 'Observatori'),
    'Casa forestal': (EQ, 'Casa forestal', None),
    'Magatzem': (EQ, 'Magatzem', None),
    'Edificació': (EQ, EDIF, None),
    'Masia': (EQ, EDIF, 'Mas'),
    'Caseta de fusta': (EQ, EDIF, 'Caseta'),
    "Caseta d'anellament": (EQ, EDIF, 'Caseta'),
    'Antiga barraca de pescadors': (EQ, EDIF, 'Barraca'),
    'Antic corral de pedra': (EQ, EDIF, 'Corral'),
    "Garita de control d'accés": (EQ, "Control d'accés", None),
    'Museu': (EQ, CEA, 'Museu'),
    'Centre de documentació': (EQ, CEA, 'Centre de documentació'),
    'Aula': (EQ, CEA, 'Aula de natura'),
    'Pou': ('Infraestructura hídrica', 'Pous', None),
}

def main():
    cat_path, el_path = DATA / 'catalegs.json', DATA / 'elements.json'
    cat = json.loads(cat_path.read_text(encoding='utf-8'))
    cat['equipaments'] = CAT_JSON
    cat_path.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

    valid = {(a, e['nom']): set(e.get('tipus', [])) for a, els in CATALEG for e in els}
    for k, (a, e, t) in PROPOSTA_INICIAL.items():
        assert (a, e) in valid and (t is None or t in valid[(a, e)]), k

    els = json.loads(el_path.read_text(encoding='utf-8'))
    nous = omplerts = 0
    for el in els:
        if 'equipament' in el and any(el['equipament'].values()):
            continue
        a, e, t = PROPOSTA_INICIAL.get(el['identificacio'].get('tipus_element'), (None, None, None))
        nou = {'ambit': a, 'element': e, 'tipus': t}
        # el camp es col·loca just després d'«identificacio»
        refet = {}
        for k, v in el.items():
            if k == 'equipament':
                continue
            refet[k] = v
            if k == 'identificacio':
                refet['equipament'] = nou
        el.clear(); el.update(refet)
        nous += 1; omplerts += a is not None
    el_path.write_text(json.dumps(els, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Catàleg: {len(CAT_JSON)} àmbits, {sum(len(e) for _, e in CATALEG)} elements.')
    print(f'Elements: {nous} amb el camp «equipament» afegit; {omplerts} amb proposta inicial; {nous - omplerts} per classificar.')

if __name__ == '__main__':
    main()

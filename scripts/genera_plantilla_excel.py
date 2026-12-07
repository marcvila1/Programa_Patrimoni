#!/usr/bin/env python3
"""
Genera la plantilla Excel de pujada massiva de béns patrimonials (plantilles/Plantilla_pujada_massiva_bens.xlsx).

Llegeix la classificació (data/catalegs.json › equipaments), les unitats i els estats de conservació, i crea:
  · «Instruccions»  com s'omple i què s'hi pot posar
  · «Béns»          full que es puja al programa (una fila per bé), amb desplegables dependents Àmbit › Element › Tipus
  · «Classificació» taula de consulta de tots els àmbits, elements i tipus
  · «Llistes»       llistes que alimenten els desplegables (full ocult)

Les capçaleres del full «Béns» han de coincidir amb les que reconeix index.html (PujadaMassiva › COLUMNES).

Ús:  python3 scripts/genera_plantilla_excel.py
"""
import json, pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.utils import get_column_letter as L

ARREL = pathlib.Path(__file__).resolve().parent.parent
cat = json.loads((ARREL / 'data/catalegs.json').read_text(encoding='utf-8'))
espais = json.loads((ARREL / 'data/espais.json').read_text(encoding='utf-8'))
unitats = {u['codi']: u['nom'] for u in json.loads((ARREL / 'data/unitats_promotores.json').read_text(encoding='utf-8'))['unitats']}
EQ = cat['equipaments']
ESTATS = list(cat['tancats']['estat_conservacio'].values())
MAX_FILES = 1000
VERD, VERD_FOSC, GRIS = '088074', '00756A', 'F3F3F1'

# (clau, capçalera, amplada, obligatori)
COLS = [
    ('espai', 'Espai natural (codi) *', 22), ('codi', 'Codi del bé', 22), ('nom', 'Nom *', 34), ('ambit', 'Àmbit *', 30),
    ('element', 'Element', 42), ('tipus', 'Tipus', 28), ('tipus_element', "Tipus d'element (text lliure)", 26), ('municipi', 'Municipi', 22),
    ('adreca', 'Adreça', 28), ('cp', 'Codi postal', 12), ('x', 'UTM X', 12), ('y', 'UTM Y', 12), ('altitud', 'Altitud (m)', 12),
    ('estat', 'Estat de conservació', 20), ('titular', 'Titular', 26), ('propietari', 'Propietari', 26), ('us', 'Ús principal', 28),
    ('obert', 'Obert al públic', 14), ('superficie', 'Superfície (m²)', 14), ('observacions', 'Observacions', 40),
]
COL = {k: L(i + 1) for i, (k, _, _) in enumerate(COLS)}

wb = Workbook()
fi = Side(style='thin', color='BDBDBD')
vora = Border(left=fi, right=fi, top=fi, bottom=fi)

# ---------- Llistes (ocult) ----------
ll = wb.active; ll.title = 'Llistes'
ll['A1'], ll['B1'] = 'Àmbit', 'Nom de la llista d\'elements'
ll['D1'], ll['E1'] = 'Àmbit|Element', 'Nom de la llista de tipus'
ll['G1'], ll['H1'] = 'Espais naturals', 'Nom'
ll['J1'] = 'Estats de conservació'
ll['K1'] = 'Sí/No'
for c in 'ABDEGHJK': ll[f'{c}1'].font = Font(bold=True)
col_dades = 13   # M en endavant: llistes d'elements i tipus
def afegeix_llista(nom, valors):
    global col_dades
    c = L(col_dades)
    for i, v in enumerate(valors, start=2): ll[f'{c}{i}'] = v
    wb.defined_names[nom] = DefinedName(nom, attr_text=f"Llistes!${c}$2:${c}${len(valors) + 1}")
    col_dades += 1
fila_a = fila_e = 2
for ia, a in enumerate(EQ, start=1):
    nom_e = f'E_{ia:02d}'
    ll[f'A{fila_a}'] = a['ambit']; ll[f'B{fila_a}'] = nom_e if a['elements'] else 'E_BUIT'; fila_a += 1
    if a['elements']: afegeix_llista(nom_e, [e['nom'] for e in a['elements']])
    for ie, e in enumerate(a['elements'], start=1):
        nom_t = f'T_{ia:02d}_{ie:02d}'
        ll[f'D{fila_e}'] = f"{a['ambit']}|{e['nom']}"; ll[f'E{fila_e}'] = nom_t if e.get('tipus') else 'T_BUIT'; fila_e += 1
        if e.get('tipus'): afegeix_llista(nom_t, e['tipus'])
for nom in ('E_BUIT', 'T_BUIT'): afegeix_llista(nom, [''])
codis = sorted(c for c in unitats if c in espais)
for i, c in enumerate(codis, start=2): ll[f'G{i}'], ll[f'H{i}'] = c, unitats[c]
for i, v in enumerate(ESTATS, start=2): ll[f'J{i}'] = v
ll['K2'], ll['K3'] = 'Sí', 'No'
wb.defined_names['L_ESPAIS'] = DefinedName('L_ESPAIS', attr_text=f'Llistes!$G$2:$G${len(codis) + 1}')
wb.defined_names['L_AMBITS'] = DefinedName('L_AMBITS', attr_text=f'Llistes!$A$2:$A${len(EQ) + 1}')
wb.defined_names['L_ESTATS'] = DefinedName('L_ESTATS', attr_text=f'Llistes!$J$2:$J${len(ESTATS) + 1}')
wb.defined_names['L_SINO'] = DefinedName('L_SINO', attr_text='Llistes!$K$2:$K$3')
ll.sheet_state = 'hidden'

# ---------- Béns ----------
bs = wb.create_sheet('Béns', 0)
for i, (k, cap, w) in enumerate(COLS, start=1):
    c = bs.cell(1, i, cap)
    c.font = Font(bold=True, color='FFFFFF'); c.alignment = Alignment(vertical='center', wrap_text=True)
    c.fill = PatternFill('solid', fgColor=VERD_FOSC if cap.endswith('*') else VERD); c.border = vora
    bs.column_dimensions[L(i)].width = w
bs.row_dimensions[1].height = 34
bs.freeze_panes = 'D2'
bs.auto_filter.ref = f'A1:{L(len(COLS))}{MAX_FILES + 1}'
rng = lambda k: f'{COL[k]}2:{COL[k]}{MAX_FILES + 1}'
def validacio(tipus='list', formula=None, stop=True, titol='', msg='', **kw):
    dv = DataValidation(type=tipus, formula1=formula, allow_blank=True, showErrorMessage=True,
                        errorStyle='stop' if stop else 'warning', errorTitle=titol or 'Valor no vàlid', error=msg, **kw)
    bs.add_data_validation(dv); return dv
validacio(formula='=L_ESPAIS', titol='Espai natural', msg='Tria un codi de la llista (vegeu «Instruccions»).').add(rng('espai'))
validacio(formula='=L_AMBITS', titol='Àmbit', msg='Tria un àmbit de la llista.').add(rng('ambit'))
validacio(formula=f"=INDIRECT(VLOOKUP(${COL['ambit']}2,Llistes!$A$2:$B${len(EQ) + 1},2,FALSE))", stop=False, titol='Element',
          msg="L'element ha de ser de l'àmbit triat. Si no surt a la llista, revisa'l.").add(rng('element'))
n_dep = fila_e - 1
validacio(formula=f"=INDIRECT(VLOOKUP(${COL['ambit']}2&\"|\"&${COL['element']}2,Llistes!$D$2:$E${n_dep},2,FALSE))", stop=False, titol='Tipus',
          msg="El tipus ha de ser de l'element triat (o un text lliure si l'element és «Altres»).").add(rng('tipus'))
validacio(formula='=L_ESTATS', titol='Estat de conservació', msg='Tria un estat de la llista.').add(rng('estat'))
validacio(formula='=L_SINO', titol='Obert al públic', msg='Sí o No.').add(rng('obert'))
for k, lo, hi, tit in (('x', 250000, 540000, 'UTM X'), ('y', 4480000, 4760000, 'UTM Y'), ('altitud', 0, 3200, 'Altitud')):
    validacio('whole', str(lo), formula2=str(hi), operator='between', titol=tit, msg=f'Ha de ser un nombre enter entre {lo:,} i {hi:,}.'.replace(',', '.')).add(rng(k))
validacio('decimal', '0', formula2='10000000', operator='between', titol='Superfície', msg='Ha de ser un nombre positiu.').add(rng('superficie'))

# ---------- Classificació (consulta) ----------
cl = wb.create_sheet('Classificació')
for i, (t, w) in enumerate((('Àmbit', 40), ('Element', 70), ('Tipus', 34)), start=1):
    c = cl.cell(1, i, t); c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor=VERD); cl.column_dimensions[L(i)].width = w
r = 2
for a in EQ:
    if not a['elements']: cl.cell(r, 1, a['ambit']); r += 1; continue
    for e in a['elements']:
        tipus = e.get('tipus') or ['(entrada manual)' if e.get('manual') else '']
        for t in tipus:
            cl.cell(r, 1, a['ambit']); cl.cell(r, 2, e['nom']); cl.cell(r, 3, t); r += 1
cl.freeze_panes = 'A2'; cl.auto_filter.ref = f'A1:C{r - 1}'

# ---------- Instruccions ----------
ins = wb.create_sheet('Instruccions', 0)
ins.column_dimensions['A'].width = 4; ins.column_dimensions['B'].width = 120
ins['B1'] = 'Pujada massiva de béns patrimonials · Motor de Patrimoni DGPAMN'; ins['B1'].font = Font(bold=True, size=14, color=VERD_FOSC)
linies = [
    ('', ''),
    ('Com es fa', None),
    ('1.', "Omple el full «Béns»: una fila per bé patrimonial (edifici, camí, font, senyal, pista…). No cal omplir totes les columnes."),
    ('2.', 'Obligatoris (marcats amb *): Espai natural, Nom i Àmbit. L\'Element també ho és quan l\'àmbit en té.'),
    ('3.', "Fes servir els desplegables. L'Element depèn de l'Àmbit i el Tipus depèn de l'Element: tria'ls en aquest ordre."),
    ('4.', 'Desa el fitxer com a .xlsx (no .xls ni .csv).'),
    ('5.', "Al programa: Gestió del Patrimoni › «📥 Pujada massiva (Excel)». Es revisa tot el fitxer abans de desar res i s'indiquen les files amb errors."),
    ('', ''),
    ('Camps', None),
    ('·', "Espai natural: codi de la llista (p. ex. PNAE). A «Llistes» hi ha el nom de cada espai."),
    ('·', "Codi del bé: opcional. Si es deixa buit es genera a partir del nom (p. ex. «Pista de Coll» → pista_de_coll). L'identificador final és ESPAI/codi."),
    ('·', "Àmbit › Element › Tipus: classificació de l'equipament (full «Classificació»). Quan l'element és «Altres», el Tipus és de text lliure."),
    ('·', "Tipus d'element (text lliure): etiqueta que es mostra a la llista. Si es deixa buit s'omple amb el nom curt de l'element."),
    ('·', 'UTM X i UTM Y: ETRS89 / UTM 31N. Cal omplir-les totes dues o cap. Es poden afegir després clicant el mapa a la fitxa.'),
    ('·', 'Codi postal: 5 xifres de Catalunya. Obert al públic: Sí o No. Superfície en m². Altitud en metres.'),
    ('', ''),
    ('Què fa el programa', None),
    ('·', "Només dona d'alta béns nous: si l'identificador ja existeix, la fila es rebutja i no se sobreescriu res."),
    ('·', "Els béns entren com a «Operatiu». La resta de dades (règim jurídic, zones, fotografies…) es completa després des de la fitxa."),
    ('·', "Cada bé queda al registre de canvis amb la persona responsable i el motiu «Pujada massiva des d'Excel»."),
    ('·', "Si hi ha files amb errors, es pot importar només les correctes i tornar a pujar les altres un cop corregides."),
]
for i, (a, b) in enumerate(linies, start=2):
    ins[f'A{i}'] = a
    if b is None: ins[f'B{i}'] = a; ins[f'A{i}'] = ''; ins[f'B{i}'].font = Font(bold=True, size=12, color=VERD_FOSC)
    else: ins[f'B{i}'] = b; ins[f'B{i}'].alignment = Alignment(wrap_text=True, vertical='top')

wb.active = 1
out = ARREL / 'plantilles' / 'Plantilla_pujada_massiva_bens.xlsx'
out.parent.mkdir(exist_ok=True)
wb.save(out)
print('Plantilla escrita:', out, f'· {len(EQ)} àmbits, {sum(len(a["elements"]) for a in EQ)} elements')

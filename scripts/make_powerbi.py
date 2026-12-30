"""Writes the Power BI project (PBIP): semantic model (TMDL) and two report pages."""
import json, pathlib, shutil
root = pathlib.Path(__file__).resolve().parents[1] / "powerbi"
N = "NHSWaits"
RAW = "https://raw.githubusercontent.com/ragul-varadharajan/nhs-ae-waiting-times/main/data/clean/"
S = "https://developer.microsoft.com/json-schemas/fabric/"
def w(path, content):
    p = root / path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content if isinstance(content, str) else json.dumps(content, indent=2))
shutil.rmtree(root, ignore_errors=True)

w(f"{N}.pbip", {"$schema": S+"pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                "artifacts": [{"report": {"path": f"{N}.Report"}}], "settings": {"enableAutoRecovery": True}})
m, r = f"{N}.SemanticModel", f"{N}.Report"
w(f"{m}/definition.pbism", {"version": "4.2", "settings": {}})
w(f"{m}/definition/database.tmdl", "database\n\tcompatibilityLevel: 1567\n")
w(f"{m}/definition/model.tmdl", "model Model\n\tculture: en-GB\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n")

TYPES = {"d": ("dateTime", "type date"), "s": ("string", "type text"), "n": ("double", "type number")}
def table(name, cols, measures):
    out = [f"table {name}\n"]
    for mname, dax, fmt in measures:
        out.append(f"\tmeasure '{mname}' = {dax}\n\t\tformatString: {fmt}\n")
    for c, t in cols:
        out.append(f"\tcolumn {c}\n\t\tdataType: {TYPES[t][0]}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {c}\n")
    types = ", ".join(f'{{"{c}", {TYPES[t][1]}}}' for c, t in cols)
    out.append(f"""\tpartition {name} = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Source = Csv.Document(Web.Contents("{RAW}{name}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t\t    Headers = Table.PromoteHeaders(Source),
\t\t\t\t    Typed = Table.TransformColumnTypes(Headers, {{{types}}}, "en-US")
\t\t\t\tin
\t\t\t\t    Typed
""")
    w(f"{m}/definition/tables/{name}.tmdl", "\n".join(out))

table("national_month", [("month","d"),("attendances","n"),("pct_within_4h","n"),("pct_within_4h_type1","n"),("waits_12h","n")],
 [("Within 4h %", "AVERAGE(national_month[pct_within_4h])", "0.0"), ("Major A&E within 4h %", "AVERAGE(national_month[pct_within_4h_type1])", "0.0"), ("12h waits", "SUM(national_month[waits_12h])", "#,0"), ("Total attendances", "SUM(national_month[attendances])", "#,0")])
table("trust_month", [("month","d"),("trust","s"),("region","s"),("attendances","n"),("within_4h","n"),("waits_12h","n")],
 [("Trust within 4h %", "DIVIDE(SUM(trust_month[within_4h]), SUM(trust_month[attendances])) * 100", "0.0"), ("Trust 12h waits", "SUM(trust_month[waits_12h])", "#,0")])
def col(t, c): return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}, "queryRef": f"{t}.{c}"}
def mea(t, c): return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}, "queryRef": f"{t}.{c}"}
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def visual(page, name, kind, x, y, wd, ht, title, roles):
    w(f"{r}/definition/pages/{page}/visuals/{name}/visual.json", {
        "$schema": S+"item/report/definition/visualContainer/1.0.0/schema.json", "name": name,
        "position": {"x": x, "y": y, "width": wd, "height": ht, "z": 0, "tabOrder": 0},
        "visual": {"visualType": kind,
                   "query": {"queryState": {k: {"projections": v} for k, v in roles.items()}},
                   "visualContainerObjects": {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{title}'")}}]}}})

w(f"{r}/definition.pbir", {"$schema": S+"item/report/definitionProperties/2.0.0/schema.json", "version": "4.0",
                           "datasetReference": {"byPath": {"path": f"../{m}"}}})
w(f"{r}/definition/version.json", {"$schema": S+"item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
w(f"{r}/definition/report.json", {"$schema": S+"item/report/definition/report/1.0.0/schema.json", "themeCollection": {}, "layoutOptimization": "None"})
pages = [('overview', 'National trend'), ('trusts', 'Regions and trusts')]
w(f"{r}/definition/pages/pages.json", {"$schema": S+"item/report/definition/pagesMetadata/1.0.0/schema.json",
                                       "pageOrder": [p for p, _ in pages], "activePageName": pages[0][0]})
for p, title in pages:
    w(f"{r}/definition/pages/{p}/page.json", {"$schema": S+"item/report/definition/page/1.0.0/schema.json",
        "name": p, "displayName": title, "displayOption": "FitToPage", "width": 1280, "height": 720})

n="national_month"; t="trust_month"
visual("overview","slicer","slicer",20,10,400,90,"Date range",{"Values":[col(n,"month")]})
visual("overview","card1","card",440,10,260,90,"Average % within 4 hours",{"Values":[mea(n,"Within 4h %")]})
visual("overview","card2","card",720,10,260,90,"12 hour waits",{"Values":[mea(n,"12h waits")]})
visual("overview","card3","card",1000,10,260,90,"A&E attendances",{"Values":[mea(n,"Total attendances")]})
visual("overview","trend","lineChart",20,115,1240,300,"% seen within 4 hours",{"Category":[col(n,"month")],"Y":[mea(n,"Within 4h %"),mea(n,"Major A&E within 4h %")]})
visual("overview","waits","clusteredColumnChart",20,430,1240,280,"12 hour waits by month",{"Category":[col(n,"month")],"Y":[mea(n,"12h waits")]})
visual("trusts","region","clusteredBarChart",20,20,500,680,"Major A&E: % within 4 hours by region",{"Category":[col(t,"region")],"Y":[mea(t,"Trust within 4h %")]})
visual("trusts","table","tableEx",540,20,720,680,"Trusts (major A&E)",{"Values":[col(t,"trust"),col(t,"region"),mea(t,"Trust within 4h %"),mea(t,"Trust 12h waits")]})

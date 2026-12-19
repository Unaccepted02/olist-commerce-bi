"""Build a native PBIP report from the published aggregate CSVs."""
import csv
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "powerbi"
NAME = "Olist Commerce"
REPORT = DEST / f"{NAME}.Report"
MODEL = DEST / f"{NAME}.SemanticModel"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
DEFINITION = "item/report/definition/"


def save(path, data, contract=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if contract:
        data = {"$schema": SCHEMA + contract + "/schema.json", **data}
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read(name):
    with (ROOT / "results" / f"{name}.csv").open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def measure(name, expression, format_string="#,0"):
    return {"name": name, "expression": expression, "formatString": format_string}


def table(name, columns, rows, measures):
    model_types = {"text": "string", "Int64.Type": "int64", "Currency.Type": "decimal"}
    fields = [
        {"name": key, "dataType": model_types[kind], "sourceColumn": key,
         "isHidden": hidden, "summarizeBy": "none"}
        for key, kind, hidden in columns
    ]
    identifiers = ", ".join(json.dumps(key) for key, _, _ in columns)
    types = ", ".join("{" + json.dumps(key) + ", " +
                      ("type text" if kind == "text" else kind) + "}"
                      for key, kind, _ in columns)
    data_rows = ["        {" + ", ".join(json.dumps(x) if isinstance(x, str) else str(x)
                                       for x in row) + "}" for row in rows]
    expression = [
        "let",
        "    Source = #table({" + identifiers + "}, {",
        ",\n".join(data_rows),
        "    }),",
        "    Typed = Table.TransformColumnTypes(Source, {" + types + '}, "en-US")',
        "in",
        "    Typed",
    ]
    return {
        "name": name, "columns": fields, "measures": measures,
        "partitions": [{"name": name, "mode": "import",
                        "source": {"type": "m", "expression": "\n".join(expression).splitlines()}}],
    }


MONEY = '"R$ "#,0.00'
PERCENT = "0.00%"


def model():
    monthly = read("monthly")
    buyers = read("repeat_buyers")
    delivery = read("delivery_reviews")
    assert monthly and len(buyers) == 1 and {row["is_late"] for row in delivery} == {"0", "1"}
    assert len(delivery) == 2
    assert len({row["purchase_month"] for row in monthly}) == len(monthly)
    for row in monthly:
        assert int(row["delivered_orders"]) > 0 and Decimal(row["item_gmv"]) >= 0
    for row in delivery:
        assert 0 <= int(row["low_reviews"]) <= int(row["reviewed_orders"])
    snapshot = buyers[0]
    assert 0 <= int(snapshot["repeat_buyers"]) <= int(snapshot["buyers"])
    return [
        table("Sales", [("Month", "text", False), ("Year", "text", False),
                        ("Order count", "Int64.Type", True), ("GMV", "Currency.Type", True)],
              [(row["purchase_month"], row["purchase_month"][:4], int(row["delivered_orders"]),
                Decimal(row["item_gmv"])) for row in monthly],
              [measure("Delivered Orders", "SUM(Sales[Order count])"),
               measure("Item GMV", "SUM(Sales[GMV])", MONEY),
               measure("Item AOV", "DIVIDE([Item GMV], [Delivered Orders])", MONEY)]),
        table("Buyers", [("Buyer count", "Int64.Type", True), ("Repeat count", "Int64.Type", True)],
              [(int(snapshot["buyers"]), int(snapshot["repeat_buyers"]))],
              [measure("Observed Buyers", "SUM(Buyers[Buyer count])"),
               measure("Repeat Buyers", "SUM(Buyers[Repeat count])"),
               measure("Observed Repeat Rate", "DIVIDE([Repeat Buyers], [Observed Buyers])", PERCENT)]),
        table("Delivery", [("Timing", "text", False), ("Reviewed count", "Int64.Type", True),
                           ("Low count", "Int64.Type", True)],
              [("Late" if row["is_late"] == "1" else "On time", int(row["reviewed_orders"]),
                int(row["low_reviews"])) for row in delivery],
              [measure("Reviewed Orders", "SUM(Delivery[Reviewed count])"),
               measure("Low Reviews", "SUM(Delivery[Low count])"),
               measure("Low Review Rate", "DIVIDE([Low Reviews], [Reviewed Orders])", PERCENT)]),
    ]


def literal(value):
    if isinstance(value, bool):
        encoded = str(value).lower()
    elif isinstance(value, int):
        encoded = f"{value}D"
    else:
        encoded = "'" + value.replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": encoded}}}


def field(table_name, name, kind):
    return {kind: {"Expression": {"SourceRef": {"Entity": table_name}}, "Property": name}}


def projection(table_name, name, kind):
    return {"field": field(table_name, name, kind), "queryRef": f"{table_name}.{name}",
            "nativeQueryRef": name, "active": True}


class Page:
    def __init__(self, key, title):
        self.key = key
        self.title = title
        self.visuals = []
        self.interactions = []

    def add(self, kind, title, rect, roles=None, sort=None, note=None):
        x, y, width, height = rect
        name = f"{self.key}{len(self.visuals) + 1:04d}"
        appearance = {"show": literal(bool(title)), "text": literal(title),
                      "fontColor": {"solid": {"color": literal("#123337")}}, "fontSize": literal(13),
                      "bold": literal(True), "fontFamily": literal("Segoe UI")}
        config = {"visualType": kind, "drillFilterOtherVisuals": True,
                  "visualContainerObjects": {
                      "title": [{"properties": appearance}],
                      "background": [{"properties": {"show": literal(True),
                          "color": {"solid": {"color": literal("#FFFFFF")}},
                          "transparency": literal(0)}}],
                  }}
        if kind == "card":
            config["objects"] = {
                "labels": [{"properties": {"fontSize": literal(26), "labelDisplayUnits": literal(1),
                    "color": {"solid": {"color": literal("#006C67")}}}}],
                "categoryLabels": [{"properties": {"show": literal(False)}}],
            }
        if kind == "barChart":
            config["objects"] = {"labels": [{"properties": {"show": literal(True),
                "fontSize": literal(12), "labelPrecision": literal(2)}}]}
        if kind in ("barChart", "lineChart"):
            config.setdefault("objects", {})["dataPoint"] = [{"properties": {
                "defaultColor": {"solid": {"color": literal("#087F78")}}}}]
        if roles:
            config["query"] = {"queryState": {
                role: {"projections": [projection(*entry) for entry in entries]}
                for role, entries in roles.items()
            }}
        if sort:
            config["query"]["sortDefinition"] = {"sort": [
                {"field": field(*sort), "direction": "Ascending"}]}
        if note:
            config["objects"] = {"general": [{"properties": {"paragraphs": [
                {"textRuns": [{"value": line, "textStyle": {
                    "fontSize": f"{size}pt", "color": "#123337", "fontFamily": "Segoe UI",
                    "fontWeight": "bold" if size >= 20 else "normal",
                }}]} for line, size in note
            ]}}]}
        self.visuals.append((name, {"name": name, "position": {
            "x": x, "y": y, "height": height, "width": width,
            "z": len(self.visuals) * 1000, "tabOrder": len(self.visuals) * 1000,
        }, "visual": config}))
        return name

    def filter(self, source, targets):
        self.interactions.extend({"source": source, "target": target, "type": "DataFilter"}
                                 for target in targets)

    def header(self, title, description):
        self.add("textbox", "", (24, 18, 1152, 98), note=[(title, 25), (description, 12)])

    def cards(self, table_name, names):
        return [self.add("card", name, (24 + index * 388, 132, 376, 106),
                         {"Values": [(table_name, name, "Measure")]})
                for index, name in enumerate(names)]

    def write(self):
        folder = REPORT / "definition" / "pages" / self.key
        save(folder / "page.json", {
            "name": self.key, "displayName": self.title, "displayOption": "FitToPage",
            "width": 1200, "height": 690, "visualInteractions": self.interactions,
            "objects": {"background": [{"properties": {
                "color": {"solid": {"color": literal("#EAF3F2")}},
                "transparency": literal(0),
            }}]},
        }, DEFINITION + "page/1.0.0")
        for name, config in self.visuals:
            save(folder / "visuals" / name / "visual.json", config,
                 DEFINITION + "visualContainer/2.0.0")


def report_pages():
    sales = Page("olistSales", "01  Sales")
    sales.header("Olist Commerce | Sales", "Delivered orders by purchase month | Brazil, 2016-2018")
    cards = sales.cards("Sales", ["Delivered Orders", "Item GMV", "Item AOV"])
    year = sales.add("slicer", "Purchase year", (872, 254, 304, 168),
                     {"Values": [("Sales", "Year", "Column")]})
    trend = sales.add("lineChart", "Monthly item GMV (BRL)", (24, 254, 832, 412),
                      {"Category": [("Sales", "Month", "Column")],
                       "Y": [("Sales", "Item GMV", "Measure")]},
                      sort=("Sales", "Month", "Column"))
    sales.add("textbox", "", (872, 438, 304, 228), note=[
        ("Reading the sales trend", 16),
        ("GMV sums merchandise prices. AOV divides GMV by delivered orders.", 12),
        ("The first and last months may be partial.", 12),
    ])
    sales.filter(year, [*cards, trend])
    sales.filter(trend, cards)

    delivery = Page("olistDelivery", "02  Delivery")
    delivery.header("Olist Commerce | Delivery", "Delivered orders with a valid review and known delivery timing")
    cards = delivery.cards("Delivery", ["Reviewed Orders", "Low Reviews", "Low Review Rate"])
    timing = delivery.add("slicer", "Delivery timing", (872, 254, 304, 168),
                          {"Values": [("Delivery", "Timing", "Column")]})
    compare = delivery.add("barChart", "Low review rate by delivery timing", (24, 254, 832, 412),
                           {"Category": [("Delivery", "Timing", "Column")],
                            "Y": [("Delivery", "Low Review Rate", "Measure")],
                            "Tooltips": [("Delivery", "Reviewed Orders", "Measure"),
                                         ("Delivery", "Low Reviews", "Measure")]})
    delivery.add("textbox", "", (872, 438, 304, 228), note=[
        ("Reading the comparison", 16),
        ("Low reviews are ratings of 1 or 2. The latest valid review represents each order.", 12),
        ("The rate uses reviewed orders as its denominator. The association is observational.", 12),
    ])
    delivery.filter(timing, [*cards, compare])
    delivery.filter(compare, cards)

    buyers = Page("olistBuyers", "03  Repeat buyers")
    buyers.header("Olist Commerce | Repeat buyers", "Full-snapshot buyer counts | Brazil, 2016-2018")
    buyers.cards("Buyers", ["Observed Buyers", "Repeat Buyers", "Observed Repeat Rate"])
    buyers.add("textbox", "", (24, 254, 1152, 208), note=[
        ("How repeat buying is counted", 20),
        ("A repeat buyer placed at least two orders that were delivered. Each buyer is counted once using Olist's cross-order customer identifier.", 13),
        ("The rate uses all observed buyers with a delivered order. The published buyer counts describe the entire snapshot, and later purchases are outside the observation window.", 13),
    ])
    return [sales, delivery, buyers]


def main():
    tables = model()
    save(DEST / f"{NAME}.pbip", {"version": "1.0",
         "artifacts": [{"report": {"path": REPORT.name}}], "settings": {"enableAutoRecovery": True}},
         "pbip/pbipProperties/1.0.0")
    save(REPORT / "definition.pbir", {"version": "4.0", "datasetReference": {
        "byPath": {"path": f"../{MODEL.name}"}}}, "item/report/definitionProperties/2.0.0")
    save(MODEL / "definition.pbism", {"version": "1.0", "settings": {}},
         "item/semanticModel/definitionProperties/1.0.0")
    save(MODEL / "model.bim", {"name": NAME, "compatibilityLevel": 1567, "model": {
        "culture": "en-US", "defaultPowerBIDataSourceVersion": "powerBI_V3",
        "sourceQueryCulture": "en-US", "tables": tables,
        "annotations": [{"name": "PBI_QueryOrder", "value": json.dumps([t["name"] for t in tables])}],
    }})
    save(REPORT / "definition" / "version.json", {"version": "2.0.0"},
         DEFINITION + "versionMetadata/1.0.0")
    save(REPORT / "definition" / "report.json", {"layoutOptimization": "None",
         "themeCollection": {"baseTheme": {"name": "CY24SU06",
                                           "reportVersionAtImport": "5.55",
                                           "type": "SharedResources"}},
         "resourcePackages": [{"name": "SharedResources", "type": "SharedResources",
                               "items": [{"name": "CY24SU06", "path": "BaseThemes/CY24SU06.json",
                                          "type": "BaseTheme"}]}]},
         DEFINITION + "report/1.0.0")
    pages = report_pages()
    save(REPORT / "definition" / "pages" / "pages.json",
         {"pageOrder": [page.key for page in pages], "activePageName": pages[0].key},
         DEFINITION + "pagesMetadata/1.0.0")
    for page in pages:
        page.write()


if __name__ == "__main__":
    main()

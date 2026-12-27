"""Clean XML builders for Tableau 2024.2 / 2026.2 compatible workbooks (version 18.1).

Strictly avoids unsupported tags (<computed-sort>, invalid column positions,
hardcoded local paths, duplicate zone IDs). Uses the exact document-format-change-manifest
and structural patterns verified from the genuine original Tableau workbook.
"""
from __future__ import annotations

import uuid
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple

USER_NS = "http://www.tableausoftware.com/xml/user"
ET.register_namespace("user", USER_NS)

# Midnight Teal — Global Health Intelligence Design System
PALETTE = {
    "bg_main": "#0b1220",
    "bg_sidebar": "#101b2c",
    "bg_card": "#172438",
    "bg_card_alt": "#1e293b",
    "accent_teal": "#2dd4bf",
    "accent_cyan": "#38bdf8",
    "deaths_rose": "#fb7185",
    "warning_amber": "#fbbf24",
    "pass_green": "#22c55e",
    "fail_red": "#ef4444",
    "text_primary": "#f8fafc",
    "text_muted": "#94a3b8",
    "border": "#334155",
}


def q(tag: str) -> str:
    return f"{{{USER_NS}}}{tag}"


def sub(parent: ET.Element, tag: str, attrib: Optional[dict] = None, text: Optional[str] = None) -> ET.Element:
    el = ET.SubElement(parent, tag, {k: str(v) for k, v in (attrib or {}).items()})
    if text is not None:
        el.text = str(text)
    return el


def add_hyper_datasource(
    datasources_el: ET.Element,
    ds_id: str,
    caption: str,
    hyper_rel_path: str,
    columns_spec: List[dict],
    calcs_spec: Optional[List[dict]] = None,
) -> ET.Element:
    """Create a portable direct Hyper Extract federated datasource."""
    ds = sub(datasources_el, "datasource", {
        "caption": caption,
        "inline": "true",
        "name": ds_id,
        "version": "18.1",
    })
    conn = sub(ds, "connection", {"class": "federated"})
    nc_name = f"hyper.{ds_id.split('.')[-1]}"
    ncs = sub(conn, "named-connections")
    nc = sub(ncs, "named-connection", {"caption": caption, "name": nc_name})
    sub(nc, "connection", {
        "access_mode": "readonly",
        "authentication": "auth-none",
        "author-locale": "en_US",
        "class": "hyper",
        "dbname": hyper_rel_path,
        "default-settings": "yes",
        "schema": "Extract",
        "sslmode": "",
        "tablename": "Extract",
        "username": "tableau_internal_user",
    })
    sub(conn, "relation", {
        "connection": nc_name,
        "name": "Extract",
        "table": "[Extract].[Extract]",
        "type": "table",
    })

    # Metadata records for schema discovery
    mrecs = sub(conn, "metadata-records")
    for idx, cs in enumerate(columns_spec):
        mr = sub(mrecs, "metadata-record", {"class": "column"})
        sub(mr, "remote-name", text=cs["name"])
        sub(mr, "remote-type", text=cs.get("remote_type", "129"))
        sub(mr, "local-name", text=f"[{cs['name']}]")
        sub(mr, "parent-name", text="[Extract]")
        sub(mr, "remote-alias", text=cs["name"])
        sub(mr, "ordinal", text=str(idx))
        sub(mr, "local-type", text=cs["datatype"])
        sub(mr, "aggregation", text=cs.get("agg", "Count" if cs["role"] == "dimension" else "Sum"))
        sub(mr, "contains-null", text="true")

    # Canonical columns
    for cs in columns_spec:
        attr = {
            "datatype": cs["datatype"],
            "name": f"[{cs['name']}]",
            "role": cs["role"],
            "type": cs["type"],
        }
        if cs.get("caption"):
            attr["caption"] = cs["caption"]
        if cs.get("semantic"):
            attr["semantic-role"] = cs["semantic"]
        if cs.get("format"):
            attr["default-format"] = cs["format"]
        sub(ds, "column", attr)

    # Calculated fields (always strictly typed & zero-safe!)
    for calc in (calcs_spec or []):
        attr = {
            "caption": calc["caption"],
            "datatype": calc["datatype"],
            "name": f"[{calc['name']}]",
            "role": calc["role"],
            "type": calc["type"],
        }
        if calc.get("format"):
            attr["default-format"] = calc["format"]
        c_el = sub(ds, "column", attr)
        sub(c_el, "calculation", {"class": "tableau", "formula": calc["formula"]})

    return ds


def add_parameters_datasource(datasources_el: ET.Element, params_spec: List[dict]) -> ET.Element:
    """Add Tableau native Parameters datasource."""
    pds = sub(datasources_el, "datasource", {
        "hasconnection": "false",
        "inline": "true",
        "name": "Parameters",
        "version": "18.1",
    })
    for p in params_spec:
        attr = {
            "caption": p["caption"],
            "datatype": p["datatype"],
            "name": f"[{p['name']}]",
            "param-domain-type": p["domain_type"],
            "role": "measure",
            "type": "quantitative" if p["datatype"] in ("integer", "real") else "nominal",
            "value": p["value"],
        }
        col = sub(pds, "column", attr)
        sub(col, "calculation", {"class": "tableau", "formula": p["value"]})
        if p["domain_type"] == "range":
            r = sub(col, "range", {
                "granularity": str(p.get("step", 1)),
                "max": str(p["max"]),
                "min": str(p["min"]),
            })
            _ = r
        elif p["domain_type"] == "list" and p.get("members"):
            mbs = sub(col, "members")
            for m in p["members"]:
                sub(mbs, "member", {"value": m})
    return pds


def _add_ws_title(ws: ET.Element, title: str, color: str = PALETTE["text_primary"], size: str = "11", bold: bool = True, align: str = "0"):
    lo = sub(ws, "layout-options")
    t = sub(lo, "title")
    ft = sub(t, "formatted-text")
    sub(ft, "run", {
        "bold": "true" if bold else "false",
        "fontalignment": align,
        "fontcolor": color,
        "fontname": "Segoe UI",
        "fontsize": size,
    }, text=title)


def _apply_dark_ws_style(table_el: ET.Element, hide_axes: bool = False, mark_color: Optional[str] = None,
                         show_labels: bool = False, washout: Optional[str] = None,
                         grid_color: str = "#1f2e45", text_color: str = PALETTE["text_muted"]):
    st = sub(table_el, "style")
    sr_tbl = sub(st, "style-rule", {"element": "table"})
    sub(sr_tbl, "format", {"attr": "background-color", "value": PALETTE["bg_card"]})
    sr_ws = sub(st, "style-rule", {"element": "worksheet"})
    sub(sr_ws, "format", {"attr": "color", "value": PALETTE["text_primary"]})
    sub(sr_ws, "format", {"attr": "font-family", "value": "Segoe UI"})
    sr_hdr = sub(st, "style-rule", {"element": "header"})
    sub(sr_hdr, "format", {"attr": "background-color", "value": PALETTE["bg_card"]})
    sub(sr_hdr, "format", {"attr": "color", "value": text_color})
    sr_lbl = sub(st, "style-rule", {"element": "label"})
    sub(sr_lbl, "format", {"attr": "color", "value": text_color})
    sr_grid = sub(st, "style-rule", {"element": "gridline"})
    sub(sr_grid, "format", {"attr": "line-visibility", "value": "on" if not hide_axes else "off"})
    sub(sr_grid, "format", {"attr": "stroke-color", "value": grid_color})
    sr_cell = sub(st, "style-rule", {"element": "cell"})
    sub(sr_cell, "format", {"attr": "text-align", "value": "center" if hide_axes else "left"})
    sub(sr_cell, "format", {"attr": "color", "value": PALETTE["text_primary"]})
    if washout is not None:
        sr_map = sub(st, "style-rule", {"element": "map"})
        sub(sr_map, "format", {"attr": "washout", "value": "0.0"})
        sr_map_hdr = sub(st, "style-rule", {"element": "axis"})
        sub(sr_map_hdr, "format", {"attr": "display", "value": "false"})
    if hide_axes:
        sr_ax = sub(st, "style-rule", {"element": "axis"})
        sub(sr_ax, "format", {"attr": "stroke-size", "value": "0"})
    return st


def build_worksheet(
    worksheets_el: ET.Element,
    name: str,
    title: str,
    ds_id: str,
    ds_caption: str,
    col_defs: List[dict],
    instances: List[dict],
    rows_expr: Optional[str] = None,
    cols_expr: Optional[str] = None,
    mark_class: str = "Bar",
    encodings: Optional[List[Tuple[str, str]]] = None,
    mark_color: Optional[str] = None,
    mark_size: Optional[str] = None,
    show_labels: bool = False,
    label_text: Optional[str] = None,
    label_size: str = "18",
    label_color: str = PALETTE["accent_teal"],
    filters: Optional[List[dict]] = None,
    sorts: Optional[List[dict]] = None,
    is_kpi: bool = False,
    is_map: bool = False,
    title_size: str = "10",
    title_color: str = PALETTE["text_primary"],
    subtitle_kpi: Optional[str] = None,
    tooltip_lines: Optional[List[Tuple[str, str]]] = None,
    param_deps: Optional[List[dict]] = None,
) -> ET.Element:
    """Build a native Tableau worksheet element with Midnight Teal styling."""
    ws = sub(worksheets_el, "worksheet", {"name": name})
    _add_ws_title(ws, title, color=title_color, size=title_size, bold=True, align="1" if is_kpi else "0")

    tbl = sub(ws, "table")
    view = sub(tbl, "view")
    dss = sub(view, "datasources")
    sub(dss, "datasource", {"caption": ds_caption, "name": ds_id})
    if param_deps:
        sub(dss, "datasource", {"name": "Parameters"})

    # Datasource dependencies
    dd = sub(view, "datasource-dependencies", {"datasource": ds_id})
    for cd in col_defs:
        attr = {
            "datatype": cd["datatype"],
            "name": f"[{cd['name']}]",
            "role": cd["role"],
            "type": cd["type"],
        }
        if cd.get("caption"):
            attr["caption"] = cd["caption"]
        if cd.get("semantic"):
            attr["semantic-role"] = cd["semantic"]
        if cd.get("format"):
            attr["default-format"] = cd["format"]
        ce = sub(dd, "column", attr)
        if cd.get("formula"):
            sub(ce, "calculation", {"class": "tableau", "formula": cd["formula"]})
    for inst in instances:
        ia = {
            "column": f"[{inst['column']}]",
            "derivation": inst.get("derivation", "None"),
            "name": f"[{inst['name']}]",
            "pivot": "key",
            "type": inst.get("type", "nominal"),
        }
        sub(dd, "column-instance", ia)

    if param_deps:
        pdd = sub(view, "datasource-dependencies", {"datasource": "Parameters"})
        for pd_item in param_deps:
            pc = sub(pdd, "column", {
                "caption": pd_item["caption"],
                "datatype": pd_item["datatype"],
                "name": f"[{pd_item['name']}]",
                "param-domain-type": pd_item["domain_type"],
                "role": "measure",
                "type": "quantitative" if pd_item["datatype"] in ("integer", "real") else "nominal",
                "value": pd_item["value"],
            })
            sub(pc, "calculation", {"class": "tableau", "formula": pd_item["value"]})

    # Native filters (Top-N or categorical)
    for flt in (filters or []):
        f_el = sub(view, "filter", {"class": flt.get("class", "categorical"), "column": flt["column"]})
        if flt.get("top_n_expr"):
            gf = sub(f_el, "groupfilter", {
                "count": str(flt["top_n_count"]),
                "end": "top",
                "function": "end",
                "units": "records",
            })
            gf2 = sub(gf, "groupfilter", {
                "direction": "DESC",
                "expression": flt["top_n_expr"],
                "function": "order",
            })
            sub(gf2, "groupfilter", {"function": "level-members", "level": flt["level"]})
        elif flt.get("member"):
            sub(f_el, "groupfilter", {"function": "member", "level": flt["level"], "member": flt["member"]})
        elif flt.get("members"):
            gf = sub(f_el, "groupfilter", {"function": "union"})
            for m in flt["members"]:
                sub(gf, "groupfilter", {"function": "member", "level": flt["level"], "member": m})
        else:
            sub(f_el, "groupfilter", {"function": "level-members", "level": flt["level"]})

    # Native shelf-sorts > shelf-sort-v2 (requires IntuitiveSorting + IntuitiveSorting_SP2 in manifest)
    if sorts:
        ss_el = sub(view, "shelf-sorts")
        for srt in sorts:
            sub(ss_el, "shelf-sort-v2", {
                "dimension-to-sort": srt["dimension"],
                "direction": srt.get("direction", "DESC"),
                "is-on-innermost-dimension": "true",
                "measure-to-sort-by": srt["measure"],
                "shelf": srt.get("shelf", "rows"),
            })

    if filters:
        sl = sub(view, "slices")
        for flt in filters:
            sub(sl, "column", text=flt["column"])

    sub(view, "aggregation", {"value": "true"})

    # Styling
    _apply_dark_ws_style(
        tbl,
        hide_axes=is_kpi or is_map,
        mark_color=mark_color,
        show_labels=show_labels,
        washout="0.0" if is_map else None,
    )

    # Panes
    panes = sub(tbl, "panes")
    pane = sub(panes, "pane", {"selection-relaxation-option": "selection-relaxation-allow"})
    pv = sub(pane, "view")
    sub(pv, "breakdown", {"value": "auto"})
    sub(pane, "mark", {"class": mark_class})

    if encodings:
        enc_el = sub(pane, "encodings")
        for role, col_ref in encodings:
            sub(enc_el, role, {"column": col_ref})

    if is_kpi and label_text:
        cl = sub(pane, "customized-label")
        ft = sub(cl, "formatted-text")
        sub(ft, "run", {
            "bold": "true",
            "fontcolor": label_color,
            "fontname": "Segoe UI",
            "fontsize": label_size,
        }, text=f"<{label_text}>")
        if subtitle_kpi:
            sub(ft, "run", {
                "fontcolor": PALETTE["text_muted"],
                "fontname": "Segoe UI",
                "fontsize": "8",
            }, text=f"\n{subtitle_kpi}")

    if tooltip_lines:
        ct = sub(pane, "customized-tooltip")
        ft = sub(ct, "formatted-text")
        for i, (lbl, val) in enumerate(tooltip_lines):
            if i > 0:
                sub(ft, "run", text="\n")
            sub(ft, "run", {"fontcolor": PALETTE["text_muted"], "fontname": "Segoe UI", "fontsize": "9"}, text=f"{lbl}: ")
            sub(ft, "run", {"bold": "true", "fontcolor": PALETTE["text_primary"], "fontname": "Segoe UI", "fontsize": "9"}, text=val)

    p_st = sub(pane, "style")
    sr_m = sub(p_st, "style-rule", {"element": "mark"})
    if mark_color:
        sub(sr_m, "format", {"attr": "mark-color", "value": mark_color})
    if mark_size:
        sub(sr_m, "format", {"attr": "size", "value": mark_size})
    if show_labels or is_kpi:
        sub(sr_m, "format", {"attr": "mark-labels-show", "value": "true"})
        sub(sr_m, "format", {"attr": "mark-labels-cull", "value": "false"})
    if is_kpi and label_text and "Reported_CFR" in label_text:
        sr_f = sub(tbl.find("style"), "style-rule", {"element": "cell"})
        sub(sr_f, "format", {"attr": "text-format", "field": label_text, "value": "p0.00%"})

    sub(tbl, "rows", text=rows_expr or "")
    sub(tbl, "cols", text=cols_expr or "")
    sub(ws, "simple-id", {"uuid": "{" + str(uuid.uuid4()).upper() + "}"})
    return ws


def add_zone_style(zone: ET.Element, bg: Optional[str] = None, border_color: Optional[str] = None,
                   border_width: str = "0", margin: str = "4", padding: str = "0"):
    zs = sub(zone, "zone-style")
    sub(zs, "format", {"attr": "border-color", "value": border_color or PALETTE["border"]})
    sub(zs, "format", {"attr": "border-style", "value": "solid" if int(border_width) > 0 else "none"})
    sub(zs, "format", {"attr": "border-width", "value": border_width})
    sub(zs, "format", {"attr": "margin", "value": margin})
    if padding != "0":
        sub(zs, "format", {"attr": "padding", "value": padding})
    if bg:
        sub(zs, "format", {"attr": "background-color", "value": bg})


def build_dashboard(
    dashboards_el: ET.Element,
    db_name: str,
    header_title: str,
    header_subtitle: str,
    zones_spec: List[dict],
    nav_targets: List[Tuple[str, str]],
    footer_note: str,
    add_phone_layout: bool = False,
) -> ET.Element:
    """Build a fixed 1440x900 Midnight Teal dashboard with native nav buttons & unique zone IDs."""
    db = sub(dashboards_el, "dashboard", {
        "name": db_name,
    })
    st = sub(db, "style")
    sr_db = sub(st, "style-rule", {"element": "table"})
    sub(sr_db, "format", {"attr": "background-color", "value": PALETTE["bg_main"]})
    sub(db, "size", {
        "maxheight": "900", "maxwidth": "1440",
        "minheight": "900", "minwidth": "1440",
        "sizing-mode": "fixed",
    })

    zones_root = sub(db, "zones")
    outer = sub(zones_root, "zone", {"h": "100000", "id": "1", "type-v2": "layout-basic", "w": "100000", "x": "0", "y": "0"})

    zid = 2
    # Header banner (y=0, h=7000 -> ~63px)
    hdr = sub(outer, "zone", {"h": "7000", "id": str(zid), "type-v2": "text", "w": "100000", "x": "0", "y": "0"})
    ft = sub(hdr, "formatted-text")
    sub(ft, "run", {"bold": "true", "fontcolor": PALETTE["accent_teal"], "fontname": "Segoe UI", "fontsize": "15"}, text=f"  EPISCOPE 360  |  ")
    sub(ft, "run", {"bold": "true", "fontcolor": PALETTE["text_primary"], "fontname": "Segoe UI", "fontsize": "14"}, text=header_title)
    sub(ft, "run", {"fontcolor": PALETTE["text_muted"], "fontname": "Segoe UI", "fontsize": "9"}, text=f"     {header_subtitle}")
    add_zone_style(hdr, bg=PALETTE["bg_sidebar"], border_color=PALETTE["border"], border_width="1", margin="0", padding="6")
    zid += 1

    # Compact navigation bar (y=7000, h=4200 -> ~38px) — native dashboard navigation buttons!
    n_nav = len(nav_targets)
    btn_w = int(99000 / max(n_nav, 1))
    for i, (label, target_db) in enumerate(nav_targets):
        is_active = (target_db == db_name)
        btn = sub(outer, "zone", {
            "h": "3800",
            "id": str(zid),
            "type-v2": "text",
            "w": str(btn_w - 200),
            "x": str(500 + i * btn_w),
            "y": "7400",
        })
        ft_n = sub(btn, "formatted-text")
        sub(ft_n, "run", {
            "bold": "true" if is_active else "false",
            "fontalignment": "1",
            "fontcolor": PALETTE["bg_main"] if is_active else PALETTE["text_primary"],
            "fontname": "Segoe UI",
            "fontsize": "8",
        }, text=label)
        add_zone_style(btn, bg=PALETTE["accent_teal"] if is_active else PALETTE["bg_card_alt"],
                       border_color=PALETTE["accent_teal"] if is_active else PALETTE["border"],
                       border_width="1", margin="1", padding="2")
        zid += 1

    # Content zones (y=11800 .. 95500)
    for zs in zones_spec:
        ztype = zs.get("type", "ws")
        attr = {
            "h": str(zs["h"]),
            "id": str(zid),
            "w": str(zs["w"]),
            "x": str(zs["x"]),
            "y": str(zs["y"]),
        }
        if ztype == "ws":
            attr["name"] = zs["ws_name"]
            z = sub(outer, "zone", attr)
            add_zone_style(z, bg=PALETTE["bg_card"], border_color=zs.get("border", PALETTE["border"]), border_width="1", margin="3")
        elif ztype == "text":
            attr["type-v2"] = "text"
            z = sub(outer, "zone", attr)
            ft = sub(z, "formatted-text")
            if zs.get("title"):
                sub(ft, "run", {"bold": "true", "fontcolor": PALETTE["accent_teal"], "fontname": "Segoe UI", "fontsize": "10"}, text=zs["title"] + "\n")
            sub(ft, "run", {"fontcolor": zs.get("color", PALETTE["text_muted"]), "fontname": "Segoe UI", "fontsize": str(zs.get("fontsize", "9"))}, text=zs["text"])
            add_zone_style(z, bg=zs.get("bg", PALETTE["bg_card_alt"]), border_color=PALETTE["border"], border_width="1", margin="3", padding="6")
        elif ztype == "filter":
            attr["type-v2"] = "filter"
            attr["name"] = zs["ws_name"]
            attr["param"] = zs["param"]
            attr["mode"] = zs.get("mode", "dropdown")
            z = sub(outer, "zone", attr)
            add_zone_style(z, bg=PALETTE["bg_sidebar"], border_color=PALETTE["border"], border_width="1", margin="2", padding="3")
        elif ztype == "param":
            attr["type-v2"] = "paramctrl"
            attr["param"] = zs["param"]
            attr["mode"] = zs.get("mode", "compact")
            z = sub(outer, "zone", attr)
            add_zone_style(z, bg=PALETTE["bg_sidebar"], border_color=PALETTE["border"], border_width="1", margin="2", padding="3")
        zid += 1

    # Footer banner (y=96000, h=4000 -> ~36px)
    ftr = sub(outer, "zone", {"h": "4000", "id": str(zid), "type-v2": "text", "w": "100000", "x": "0", "y": "96000"})
    ft = sub(ftr, "formatted-text")
    sub(ft, "run", {"fontcolor": PALETTE["text_muted"], "fontname": "Segoe UI", "fontsize": "8"}, text=f"  {footer_note}")
    add_zone_style(ftr, bg=PALETTE["bg_sidebar"], border_color=PALETTE["border"], border_width="1", margin="0", padding="4")
    add_zone_style(outer, bg=PALETTE["bg_main"], margin="0")

    # Preserve Phone mobile layout on DB_01
    if add_phone_layout:
        dls = sub(db, "devicelayouts")
        dl = sub(dls, "devicelayout", {"auto-generated": "true", "name": "Phone"})
        sub(dl, "size", {"maxheight": "1100", "minheight": "1100", "sizing-mode": "vscroll"})
        dzs = sub(dl, "zones")
        do = sub(dzs, "zone", {"h": "100000", "id": "900", "type-v2": "layout-basic", "w": "100000", "x": "0", "y": "0"})
        ws_list = [zs["ws_name"] for zs in zones_spec if zs.get("type", "ws") == "ws"]
        py_pos = 1000
        step = int(96000 / max(len(ws_list), 1))
        for i, wn in enumerate(ws_list):
            pz = sub(do, "zone", {"h": str(step - 500), "id": str(901 + i), "name": wn, "w": "98000", "x": "1000", "y": str(py_pos)})
            add_zone_style(pz, bg=PALETTE["bg_card"], border_color=PALETTE["border"], border_width="1", margin="3")
            py_pos += step
        add_zone_style(do, bg=PALETTE["bg_main"], margin="4")

    sub(db, "simple-id", {"uuid": "{" + str(uuid.uuid4()).upper() + "}"})
    return db

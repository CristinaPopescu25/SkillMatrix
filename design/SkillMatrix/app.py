"""SkillMatrix – Employee Qualification & Performance Management System."""

from __future__ import annotations

import html
import re
from datetime import date, datetime

import pandas as pd
import psycopg
import streamlit as st

from skillmatrix_auth import ROLES, authenticate, can_access, ensure_default_admin, hash_password
from skillmatrix_db import (
    check_assignment_eligibility,
    count_leave_updates,
    db_session,
    delete_row,
    employee_polyvalence,
    get_user_profile,
    init_db,
    insert_row,
    list_assignments,
    list_audit_log,
    list_cells,
    list_departments,
    list_employee_skills,
    list_employees,
    list_leave_requests_for_review,
    list_performance_logs,
    list_skills,
    list_station_requirements,
    list_stations,
    list_training_plans,
    list_user_leave_requests,
    log_action,
    mark_leave_decisions_read,
    performance_kpis,
    query_all,
    query_one,
    request_leave,
    review_leave_request,
    save_user_profile,
    update_row,
    utc_now,
)
from skillmatrix_import import REQUIRED_FIELDS, parse_file, read_uploaded_file, validate_import_df
import skillmatrix_ui as ui

st.set_page_config(
    page_title="SkillMatrix",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

LEVEL_LABELS = {0: "0 - Neinstruit", 1: "1 - În instruire", 2: "2 - Autonom", 3: "3 - Avansat", 4: "4 - Expert/Trainer"}
LEAVE_STATUS_LABELS = {"pending": "În așteptare", "approved": "Aprobată", "rejected": "Respinsă"}
LEAVE_STATUS_TONES = {"pending": "warning", "approved": "success", "rejected": "danger"}

PAGE_ICONS = {
    "dashboard": "📊",
    "organization": "🏭",
    "employees": "👥",
    "skills": "🧩",
    "assignments": "🗓️",
    "performance": "📈",
    "import": "🔄",
    "leave": "🌴",
    "admin": "🛡️",
    "audit": "📜",
    "my_profile": "👤",
}

DEPARTMENT_COLS = {"name": "Departament", "description": "Descriere", "active": "Activ"}
CELL_COLS = {"department_name": "Departament", "name": "Celulă", "description": "Descriere", "active": "Activ"}
STATION_COLS = {"department_name": "Departament", "cell_name": "Celulă", "name": "Stație", "description": "Descriere", "active": "Activ"}
SKILL_COLS = {"name": "Skill", "category": "Categorie", "description": "Descriere", "active": "Activ"}
EMPLOYEE_COLS = {
    "code": "Cod", "full_name": "Nume complet", "email": "Email", "role_title": "Funcție",
    "department_name": "Departament", "cell_name": "Celulă", "hire_date": "Angajare", "status": "Status",
}
EMPLOYEE_SKILL_COLS = {
    "employee_name": "Angajat", "employee_code": "Cod", "skill_name": "Skill",
    "skill_category": "Categorie", "level": "Nivel", "target_level": "Țintă",
    "evaluated_at": "Evaluat", "expires_at": "Expiră", "evaluator": "Evaluator", "notes": "Note",
}
REQUIREMENT_COLS = {
    "department_name": "Departament", "cell_name": "Celulă", "station_name": "Stație",
    "skill_name": "Skill", "min_level": "Nivel minim", "mandatory": "Obligatoriu",
}
ASSIGNMENT_COLS = {
    "employee_name": "Angajat", "employee_code": "Cod", "station_name": "Stație",
    "cell_name": "Celulă", "department_name": "Departament", "start_date": "Start",
    "end_date": "Final", "assigned_by": "Alocat de", "status": "Status", "override_reason": "Motiv override",
}
PERFORMANCE_COLS = {
    "work_date": "Data", "employee_name": "Angajat", "employee_code": "Cod", "station_name": "Stație",
    "cell_name": "Celulă", "department_name": "Departament", "hours_worked": "Ore",
    "output_qty": "Output", "scrap_qty": "Rebuturi", "notes": "Note",
}
TRAINING_COLS = {
    "employee_name": "Angajat", "skill_name": "Skill", "current_level": "Nivel actual",
    "target_level": "Nivel țintă", "due_date": "Termen", "status": "Status", "notes": "Note",
}
AUDIT_COLS = {
    "created_at": "Data", "username": "Utilizator", "action": "Acțiune",
    "entity": "Entitate", "entity_id": "ID", "details": "Detalii",
}


@st.cache_resource
def init_app() -> None:
    init_db()
    ensure_default_admin()


def rerun_after_save(conn) -> None:
    conn.commit()
    st.rerun()


def current_user():
    return st.session_state.get("user")


def require_login():
    user = current_user()
    if not user:
        render_login()
        st.stop()
    return user


def render_login():
    st.markdown('<div style="height: 4vh"></div>', unsafe_allow_html=True)
    brand, card = st.columns([1.12, 1], gap="large", vertical_alignment="center")
    with brand:
        with st.container(key="login_brand"):
            st.markdown(
                f"""
                <div class="sm-login-inner">
                  <div class="sm-login-top">
                    <div class="sm-login-logo">{ui.logo_svg(40)}<span>SkillMatrix</span></div>
                    <div class="sm-login-tag">MVP · 2026</div>
                  </div>
                  <div class="sm-login-hero">
                    <div class="sm-login-eyebrow">Employee Qualification Suite</div>
                    <h1>Calificări, polivalență și performanță. Într-un singur loc.</h1>
                    <p>Platforma care leagă competențele oamenilor de cerințele stațiilor — cu alocări sigure,
                       instruire urmărită și indicatori în timp real.</p>
                    <div class="sm-login-features">
                      <div class="sm-feature">
                        <span class="sm-feature-icon">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                               stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>
                        </span>
                        <div><strong>Alocări verificate</strong><span>Eligibilitate pe stații și override justificat</span></div>
                      </div>
                      <div class="sm-feature">
                        <span class="sm-feature-icon">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                               stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m7 14 4-4 3 3 5-6"/></svg>
                        </span>
                        <div><strong>Performanță în timp real</strong><span>Productivitate, calitate și timp lucrat</span></div>
                      </div>
                      <div class="sm-feature">
                        <span class="sm-feature-icon">
                          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
                               stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>
                        </span>
                        <div><strong>Acces controlat</strong><span>Roluri, permisiuni și audit complet</span></div>
                      </div>
                    </div>
                  </div>
                  <div class="sm-login-foot">
                    <span>🔒 Sesiune securizată</span>
                    <span>RBAC &amp; audit</span>
                    <span>Date locale</span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    with card:
        with st.container(key="login_card"):
            st.markdown(
                """
                <div class="sm-login-card-kicker">Bun venit</div>
                <div class="sm-login-card-title">Autentificare</div>
                <div class="sm-login-card-sub">Introdu credențialele pentru a continua.</div>
                """,
                unsafe_allow_html=True,
            )
            with st.form("login_form"):
                username = st.text_input("Utilizator", placeholder="ex. admin")
                password = st.text_input("Parolă", type="password", placeholder="••••••••")
                submitted = st.form_submit_button("Autentificare", type="primary")
            if submitted:
                user = authenticate(username, password)
                if user:
                    st.session_state["user"] = user
                    st.rerun()
                else:
                    st.error("Utilizator sau parolă invalidă, ori cont dezactivat.")
            st.markdown(
                """
                <div class="sm-demo-hint">
                  <span class="sm-demo-label">Cont implicit</span>
                  <code>admin</code><span>·</span><code>admin123</code>
                </div>
                <div class="sm-login-note">Schimbă parola implicită înainte de utilizarea în producție.</div>
                """,
                unsafe_allow_html=True,
            )


@st.fragment(run_every="30s")
def show_leave_updates(user_id: int, is_admin: bool) -> None:
    with db_session() as conn:
        count = count_leave_updates(conn, user_id)
    if count:
        if is_admin:
            st.info(f"Concedii · cereri în așteptare: {count}")
        else:
            st.info(f"Concedii · mesaje necitite: {count}")


def sidebar(user):
    ui.sidebar_brand()
    ui.sidebar_user(user)
    pages = [
        ("dashboard", "Dashboard"),
        ("organization", "Organizație"),
        ("employees", "Angajați"),
        ("skills", "Skill Matrix & Training"),
        ("assignments", "Alocări"),
        ("performance", "Performanță"),
        ("import", "Import/Export"),
        ("leave", "Concedii"),
        ("admin", "Administrare"),
        ("audit", "Audit Log"),
        ("my_profile", "Profilul meu"),
    ]
    allowed = [(k, label) for k, label in pages if can_access(user["role"], k)]
    keys = [k for k, _ in allowed]
    labels = [f"{PAGE_ICONS.get(k, '•')}  {label}" for k, label in allowed]
    choice = st.sidebar.radio("Navigare", labels, index=0, label_visibility="collapsed")
    with st.sidebar:
        show_leave_updates(user["id"], user["role"] == "Admin")
        st.markdown('<div style="height: 10px"></div>', unsafe_allow_html=True)
        if st.button("Deconectare", key="logout"):
            st.session_state.pop("user", None)
            st.rerun()
        ui.sidebar_footer()
    return keys[labels.index(choice)]


def df_or_info(rows, msg="Nu există date."):
    if not rows:
        ui.empty_state("Nicio înregistrare", msg)
        return None
    df = pd.DataFrame(rows)
    return df


def show_table(df, columns: dict[str, str], **kwargs):
    """Display a dataframe with friendly Romanian column names and no raw IDs."""
    if df is None or df.empty:
        return
    selected = [column for column in columns if column in df.columns]
    view = df[selected].copy()
    if "active" in view.columns:
        view["active"] = view["active"].map(lambda value: "Activ" if int(value or 0) else "Inactiv")
    if "mandatory" in view.columns:
        view["mandatory"] = view["mandatory"].map(lambda value: "Da" if int(value or 0) else "Nu")
    view = view.rename(columns=columns)
    st.dataframe(view, hide_index=True, width="stretch", **kwargs)


def capitalize_status(df: pd.DataFrame, column: str = "status") -> pd.DataFrame:
    if column in df.columns:
        df = df.copy()
        df[column] = df[column].map(lambda value: str(value).capitalize() if value else value)
    return df


def ro_number(value: float, decimals: int = 0) -> str:
    """Format a number with Romanian separators (1.234,56)."""
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "\u0000").replace(".", ",").replace("\u0000", ".")


# --- Organization ---
def page_organization(user):
    ui.page_header(
        "Organizație",
        "Configurează ierarhia departamentelor, celulelor și stațiilor de lucru.",
        eyebrow="Structură",
    )
    tab1, tab2, tab3 = st.tabs(["Departamente", "Celule", "Stații"])
    with db_session() as conn:
        with tab1:
            with st.form("add_dept"):
                name = st.text_input("Nume departament")
                desc = st.text_input("Descriere")
                if st.form_submit_button("Adaugă departament", type="primary") and name.strip():
                    insert_row(conn, "departments", {"name": name.strip(), "description": desc.strip(), "active": 1})
                    log_action(conn, user, "create", "departments", name.strip(), "Departament creat")
                    st.success("Departament adăugat.")
                    rerun_after_save(conn)
            df = df_or_info(list_departments(conn), "Adaugă primul departament pentru a începe configurarea.")
            if df is not None:
                show_table(df, DEPARTMENT_COLS)
        with tab2:
            depts = list_departments(conn)
            if not depts:
                st.warning("Creează mai întâi un departament.")
            else:
                dept_map = {d["name"]: d["id"] for d in depts}
                with st.form("add_cell"):
                    dept_name = st.selectbox("Departament", list(dept_map.keys()))
                    name = st.text_input("Nume celulă")
                    desc = st.text_input("Descriere celulă")
                    if st.form_submit_button("Adaugă celulă", type="primary") and name.strip():
                        insert_row(conn, "cells", {"department_id": dept_map[dept_name], "name": name.strip(), "description": desc.strip(), "active": 1})
                        log_action(conn, user, "create", "cells", name.strip(), f"În {dept_name}")
                        st.success("Celulă adăugată.")
                        rerun_after_save(conn)
            df = df_or_info(list_cells(conn), "Nu există celule configurate încă.")
            if df is not None:
                show_table(df, CELL_COLS)
        with tab3:
            cells = list_cells(conn)
            if not cells:
                st.warning("Creează mai întâi o celulă.")
            else:
                cell_map = {f"{c['department_name']} / {c['name']}": c["id"] for c in cells}
                with st.form("add_station"):
                    cell_label = st.selectbox("Celulă", list(cell_map.keys()))
                    name = st.text_input("Nume stație")
                    desc = st.text_input("Descriere stație")
                    if st.form_submit_button("Adaugă stație", type="primary") and name.strip():
                        insert_row(conn, "stations", {"cell_id": cell_map[cell_label], "name": name.strip(), "description": desc.strip(), "active": 1})
                        log_action(conn, user, "create", "stations", name.strip(), f"În {cell_label}")
                        st.success("Stație adăugată.")
                        rerun_after_save(conn)
            df = df_or_info(list_stations(conn), "Nu există stații configurate încă.")
            if df is not None:
                show_table(df, STATION_COLS)


# --- Employees ---
def page_employees(user):
    ui.page_header(
        "Angajați",
        "Profiluri, competențe și polivalență pentru fiecare operator din organizație.",
        eyebrow="Echipă",
    )
    with db_session() as conn:
        depts = list_departments(conn)
        cells = list_cells(conn)
        dept_map = {"-": None, **{d["name"]: d["id"] for d in depts}}
        cell_map = {"-": None, **{f"{c['department_name']} / {c['name']}": c["id"] for c in cells}}
        with st.expander("➕  Adaugă angajat", expanded=False):
            with st.form("add_emp"):
                c1, c2, c3 = st.columns(3)
                code = c1.text_input("Cod angajat*")
                full_name = c2.text_input("Nume complet*")
                email = c3.text_input("Email")
                role_title = c1.text_input("Funcție")
                dept = c2.selectbox("Departament", list(dept_map.keys()))
                cell = c3.selectbox("Celulă", list(cell_map.keys()))
                hire_date = c1.date_input("Data angajării", value=date.today())
                status = c2.selectbox("Status", ["activ", "inactiv", "instruire", "concediu"])
                if st.form_submit_button("Salvează angajat", type="primary"):
                    if not code.strip() or not full_name.strip():
                        st.error("Codul și numele sunt obligatorii.")
                    else:
                        try:
                            with conn.transaction():
                                emp_id = insert_row(conn, "employees", {
                                    "code": code.strip(), "full_name": full_name.strip(), "email": email.strip(),
                                    "role_title": role_title.strip(), "department_id": dept_map[dept], "cell_id": cell_map[cell],
                                    "hire_date": hire_date.isoformat(), "status": status,
                                })
                                log_action(conn, user, "create", "employees", emp_id, full_name.strip())
                            st.success("Angajat adăugat.")
                            rerun_after_save(conn)
                        except Exception as e:
                            st.error(f"Eroare: {e}")
        rows = list_employees(conn)
        df = df_or_info(rows, "Adaugă primul angajat pentru a construi echipa.")
        if df is not None:
            f1, f2 = st.columns(2)
            status_filter = f1.multiselect("Filtru status", sorted(df["status"].unique().tolist()), default=sorted(df["status"].unique().tolist()))
            dept_filter = f2.multiselect("Filtru departament", sorted([x for x in df["department_name"].dropna().unique().tolist()]), default=sorted([x for x in df["department_name"].dropna().unique().tolist()]))
            view = df[df["status"].isin(status_filter)]
            if dept_filter:
                view = view[view["department_name"].isin(dept_filter) | view["department_name"].isna()]
            show_table(capitalize_status(view), EMPLOYEE_COLS)

            ui.section_title("Profil detaliat", "Competențe și alocări pentru angajatul selectat")
            emp_map = {f"{r['code']} - {r['full_name']}": r["id"] for r in rows}
            sel = st.selectbox("Selectează angajat", list(emp_map.keys()))
            if sel:
                emp_id = emp_map[sel]
                poly = employee_polyvalence(conn, emp_id)
                k1, k2, k3 = st.columns(3)
                k1.metric("Skill-uri totale", poly["total_skills"])
                k2.metric("Skill-uri ≥ nivel 2", poly["qualified_skills"])
                k3.metric("Polivalență", f"{poly['percent']:.0f}%")
                sk_rows = query_all(conn, """SELECT es.*, s.name AS skill_name FROM employee_skills es JOIN skills s ON s.id=es.skill_id WHERE es.employee_id=?""", (emp_id,))
                ui.section_title("Skill-uri evaluate")
                if sk_rows:
                    show_table(pd.DataFrame(sk_rows), EMPLOYEE_SKILL_COLS)
                else:
                    ui.empty_state("Nicio evaluare", "Adaugă evaluări în secțiunea Skill Matrix & Training.")
                as_rows = query_all(conn, """SELECT a.*, s.name AS station_name FROM assignments a JOIN stations s ON s.id=a.station_id WHERE a.employee_id=? ORDER BY a.start_date DESC""", (emp_id,))
                ui.section_title("Alocări")
                if as_rows:
                    show_table(capitalize_status(pd.DataFrame(as_rows)), ASSIGNMENT_COLS)
                else:
                    ui.empty_state("Nicio alocare", "Angajatul nu are alocări înregistrate.")


# --- Skills & Training ---
def page_skills(user):
    ui.page_header(
        "Skill Matrix & Training",
        "Evaluează competențele, definește cerințele stațiilor și planifică instruirea echipei.",
        eyebrow="Competențe",
    )
    tab1, tab2, tab3, tab4 = st.tabs(["Catalog skill-uri", "Matrice angajați-skill-uri", "Cerințe stații", "Planuri instruire"])
    with db_session() as conn:
        with tab1:
            with st.form("add_skill"):
                c1, c2 = st.columns(2)
                name = c1.text_input("Nume skill*")
                cat = c2.text_input("Categorie")
                desc = st.text_area("Descriere")
                if st.form_submit_button("Adaugă skill", type="primary") and name.strip():
                    try:
                        with conn.transaction():
                            sid = insert_row(conn, "skills", {"name": name.strip(), "category": cat.strip(), "description": desc.strip(), "active": 1})
                            log_action(conn, user, "create", "skills", sid, name.strip())
                        st.success("Skill adăugat.")
                        rerun_after_save(conn)
                    except Exception as e:
                        st.error(f"Eroare: {e}")
            skill_df = df_or_info(list_skills(conn), "Catalogul de skill-uri este gol. Adaugă primul skill.")
            if skill_df is not None:
                show_table(skill_df, SKILL_COLS)

        employees = list_employees(conn)
        skills = list_skills(conn)
        emp_map = {f"{e['code']} - {e['full_name']}": e["id"] for e in employees}
        skill_map = {s["name"]: s["id"] for s in skills}

        with tab2:
            if not emp_map or not skill_map:
                st.warning("Adaugă angajați și skill-uri.")
            else:
                with st.expander("➕  Adaugă sau actualizează o evaluare", expanded=False):
                    with st.form("assign_skill"):
                        c1, c2, c3 = st.columns(3)
                        emp = c1.selectbox("Angajat", list(emp_map.keys()))
                        skill = c2.selectbox("Skill", list(skill_map.keys()))
                        level = c3.selectbox("Nivel", options=[0, 1, 2, 3, 4], format_func=lambda x: LEVEL_LABELS[x], index=2)
                        target = c1.selectbox("Nivel țintă", options=[0, 1, 2, 3, 4], format_func=lambda x: LEVEL_LABELS[x], index=4)
                        evaluated = c2.date_input("Data evaluării", value=date.today())
                        expires = c3.text_input("Expiră la (YYYY-MM-DD, opțional)")
                        evaluator = c1.text_input("Evaluator", value=user["username"])
                        notes = c2.text_input("Note")
                        if st.form_submit_button("Salvează evaluare", type="primary"):
                            data = {
                                "employee_id": emp_map[emp], "skill_id": skill_map[skill], "level": int(level),
                                "target_level": int(target), "evaluated_at": evaluated.isoformat(),
                                "expires_at": expires.strip(), "evaluator": evaluator.strip(), "notes": notes.strip(),
                            }
                            existing = query_one(conn, "SELECT id FROM employee_skills WHERE employee_id=? AND skill_id=?", (data["employee_id"], data["skill_id"]))
                            if existing:
                                update_row(conn, "employee_skills", existing["id"], data)
                                log_action(conn, user, "update", "employee_skills", existing["id"], f"{emp} / {skill}")
                            else:
                                rid = insert_row(conn, "employee_skills", data)
                                log_action(conn, user, "create", "employee_skills", rid, f"{emp} / {skill}")
                            st.success("Evaluare salvată.")
                            rerun_after_save(conn)
            rows = list_employee_skills(conn)
            if rows:
                ui.section_title("Matrice de competențe", "Nivel maxim evaluat pentru fiecare angajat și skill")
                pivot = pd.DataFrame(rows).pivot_table(
                    index="employee_name", columns="skill_name", values="level", aggfunc="max",
                )
                st.markdown(ui.skill_matrix_html(pivot), unsafe_allow_html=True)
                with st.expander("Detalii evaluări", expanded=False):
                    show_table(pd.DataFrame(rows), EMPLOYEE_SKILL_COLS)
            else:
                ui.empty_state("Matrice goală", "Adaugă evaluări pentru a vedea harta de competențe.")

        with tab3:
            stations = list_stations(conn)
            st_map = {f"{s['department_name']} / {s['cell_name']} / {s['name']}": s["id"] for s in stations}
            if not st_map or not skill_map:
                st.warning("Adaugă stații și skill-uri.")
            else:
                with st.form("add_req"):
                    c1, c2, c3, c4 = st.columns(4)
                    station = c1.selectbox("Stație", list(st_map.keys()))
                    skill = c2.selectbox("Skill cerut", list(skill_map.keys()))
                    min_level = c3.selectbox("Nivel minim", options=[0, 1, 2, 3, 4], format_func=lambda x: LEVEL_LABELS[x], index=2)
                    mandatory = c4.checkbox("Obligatoriu", value=True)
                    if st.form_submit_button("Salvează cerință", type="primary"):
                        data = {"station_id": st_map[station], "skill_id": skill_map[skill], "min_level": int(min_level), "mandatory": 1 if mandatory else 0}
                        existing = query_one(conn, "SELECT id FROM station_requirements WHERE station_id=? AND skill_id=?", (data["station_id"], data["skill_id"]))
                        if existing:
                            update_row(conn, "station_requirements", existing["id"], data)
                        else:
                            insert_row(conn, "station_requirements", data)
                        log_action(conn, user, "upsert", "station_requirements", "", f"{station} / {skill}")
                        st.success("Cerință salvată.")
                        rerun_after_save(conn)
            requirements_df = df_or_info(list_station_requirements(conn), "Nu există cerințe definite pentru stații.")
            if requirements_df is not None:
                show_table(requirements_df, REQUIREMENT_COLS)

        with tab4:
            if not emp_map or not skill_map:
                st.warning("Adaugă angajați și skill-uri.")
            else:
                with st.form("add_training"):
                    c1, c2, c3 = st.columns(3)
                    emp = c1.selectbox("Angajat training", list(emp_map.keys()))
                    skill = c2.selectbox("Skill training", list(skill_map.keys()))
                    target = c3.selectbox("Nivel țintă training", options=[1, 2, 3, 4], format_func=lambda x: LEVEL_LABELS[x], index=1)
                    due = c1.date_input("Termen", value=date.today())
                    status = c2.selectbox("Status training", ["planificat", "în curs", "finalizat", "întârziat", "anulat"])
                    notes = c3.text_input("Note training")
                    cur_row = query_one(conn, "SELECT level FROM employee_skills WHERE employee_id=? AND skill_id=?", (emp_map[emp], skill_map[skill]))
                    cur_level = int(cur_row["level"]) if cur_row else 0
                    if st.form_submit_button("Salvează plan instruire", type="primary"):
                        rid = insert_row(conn, "training_plans", {
                            "employee_id": emp_map[emp], "skill_id": skill_map[skill], "current_level": cur_level,
                            "target_level": int(target), "due_date": due.isoformat(), "status": status, "notes": notes.strip(),
                        })
                        log_action(conn, user, "create", "training_plans", rid, f"{emp} / {skill}")
                        st.success("Plan de instruire salvat.")
                        rerun_after_save(conn)
            plans_df = df_or_info(list_training_plans(conn), "Nu există planuri de instruire.")
            if plans_df is not None:
                show_table(capitalize_status(plans_df), TRAINING_COLS)

# --- Assignments ---
def page_assignments(user):
    ui.page_header(
        "Alocări",
        "Repartizează operatori pe stații cu verificare automată a eligibilității și override justificat.",
        eyebrow="Operațional",
    )
    with db_session() as conn:
        employees = list_employees(conn)
        stations = list_stations(conn)
        emp_map = {f"{e['code']} - {e['full_name']}": e for e in employees}
        st_map = {f"{s['department_name']} / {s['cell_name']} / {s['name']}": s for s in stations}
        if not emp_map or not st_map:
            st.warning("Adaugă angajați și stații.")
            return
        with st.form("add_assignment"):
            c1, c2, c3 = st.columns(3)
            emp_label = c1.selectbox("Angajat", list(emp_map.keys()))
            st_label = c2.selectbox("Stație", list(st_map.keys()))
            start_d = c3.date_input("Data start", value=date.today())
            end_d = c1.text_input("Data final (YYYY-MM-DD, opțional)")
            status = c2.selectbox("Status alocare", ["activ", "planificat", "finalizat", "anulat"])
            override_reason = c3.text_input("Motiv override (dacă e cazul)")
            check = st.form_submit_button("Verifică eligibilitate")
            save = st.form_submit_button("Salvează alocare", type="primary")
            emp = emp_map[emp_label]
            station = st_map[st_label]
            elig = check_assignment_eligibility(conn, emp["id"], station["id"])
            if check or save:
                if elig["eligible"]:
                    st.success("Angajatul îndeplinește cerințele obligatorii pentru stație.")
                else:
                    st.warning("Gap-uri identificate — verifică nivelurile înainte de alocare.")
                    gaps_df = pd.DataFrame(elig["gaps"])
                    if not gaps_df.empty:
                        gaps_df = gaps_df.rename(columns={
                            "skill": "Skill", "required": "Nivel cerut", "current": "Nivel actual",
                            "mandatory": "Obligatoriu",
                        })
                        gaps_df["Obligatoriu"] = gaps_df["Obligatoriu"].map(lambda value: "Da" if value else "Nu")
                    st.dataframe(gaps_df, hide_index=True, width="stretch")
            if save:
                can_override = user["role"] in {"Admin", "Manager", "Team Lead"}
                if not elig["eligible"] and not can_override:
                    st.error("Nu ai dreptul să faci override pentru alocare neeligibilă.")
                elif not elig["eligible"] and not override_reason.strip():
                    st.error("Override-ul necesită motiv.")
                else:
                    aid = insert_row(conn, "assignments", {
                        "employee_id": emp["id"], "station_id": station["id"], "start_date": start_d.isoformat(),
                        "end_date": end_d.strip(), "assigned_by": user["username"],
                        "override_reason": override_reason.strip(), "status": status,
                    })
                    log_action(conn, user, "create", "assignments", aid, f"{emp_label} -> {st_label}; override={bool(override_reason.strip())}")
                    st.success("Alocare salvată.")
                    rerun_after_save(conn)

        ui.section_title("Alocări existente", "Istoric complet al repartizărilor pe stații")
        assignments_df = df_or_info(list_assignments(conn), "Nu există alocări înregistrate.")
        if assignments_df is not None:
            show_table(capitalize_status(assignments_df), ASSIGNMENT_COLS)

        ui.section_title("Acoperire cerințe stație", "Cine poate lucra pe stația selectată")
        st_label2 = st.selectbox("Selectează stație pentru acoperire", list(st_map.keys()), key="cov_station")
        station2 = st_map[st_label2]
        reqs = query_all(conn, """SELECT sr.*, sk.name AS skill_name FROM station_requirements sr JOIN skills sk ON sk.id=sr.skill_id WHERE sr.station_id=?""", (station2["id"],))
        if not reqs:
            st.info("Stația nu are cerințe definite.")
        else:
            cov_rows = []
            for e in employees:
                elig = check_assignment_eligibility(conn, e["id"], station2["id"])
                status_badge = ui.badge("Eligibil", "success") if elig["eligible"] else ui.badge("Neeligibil", "danger")
                cov_rows.append([
                    f'<span class="sm-cell-strong">{html.escape(e["full_name"])}</span>',
                    html.escape(e["code"]),
                    status_badge,
                    str(len(elig["mandatory_gaps"])),
                    str(len(elig["gaps"])),
                ])
            st.markdown(
                ui.table(["Angajat", "Cod", "Status", "Gap-uri obligatorii", "Gap-uri totale"], cov_rows),
                unsafe_allow_html=True,
            )


# --- Performance ---
def page_performance(user):
    ui.page_header(
        "Performanță",
        "Monitorizează timpul lucrat, productivitatea și calitatea pentru fiecare operator.",
        eyebrow="Indicatori",
    )
    with db_session() as conn:
        employees = list_employees(conn)
        stations = list_stations(conn)
        emp_map = {f"{e['code']} - {e['full_name']}": e["id"] for e in employees}
        st_map = {f"{s['department_name']} / {s['cell_name']} / {s['name']}": s["id"] for s in stations}
        with st.expander("➕  Adaugă înregistrare performanță", expanded=False):
            if not emp_map or not st_map:
                st.warning("Adaugă angajați și stații.")
            else:
                with st.form("add_perf"):
                    c1, c2, c3 = st.columns(3)
                    emp = c1.selectbox("Angajat", list(emp_map.keys()))
                    station = c2.selectbox("Stație", list(st_map.keys()))
                    work_date = c3.date_input("Data", value=date.today())
                    hours = c1.number_input("Ore lucrate", min_value=0.0, value=8.0, step=0.5)
                    output = c2.number_input("Output (bucăți)", min_value=0.0, value=0.0, step=1.0)
                    scrap = c3.number_input("Rebuturi (bucăți)", min_value=0.0, value=0.0, step=1.0)
                    notes = st.text_input("Note")
                    if st.form_submit_button("Salvează înregistrare", type="primary"):
                        if scrap > output:
                            st.error("Rebuturile nu pot depăși outputul.")
                        else:
                            pid = insert_row(conn, "performance_logs", {
                                "employee_id": emp_map[emp], "station_id": st_map[station], "work_date": work_date.isoformat(),
                                "hours_worked": float(hours), "output_qty": float(output), "scrap_qty": float(scrap), "notes": notes.strip(),
                            })
                            log_action(conn, user, "create", "performance_logs", pid, emp)
                            st.success("Înregistrare salvată.")
                            rerun_after_save(conn)

        rows = list_performance_logs(conn)
        if not rows:
            ui.empty_state("Fără înregistrări", "Adaugă prima înregistrare de performanță pentru a vedea indicatorii.")
            return
        df = pd.DataFrame(rows)
        c1, c2, c3 = st.columns(3)
        depts = ["Toate"] + sorted([x for x in df["department_name"].dropna().unique().tolist()])
        cells = ["Toate"] + sorted([x for x in df["cell_name"].dropna().unique().tolist()])
        emps = ["Toți"] + sorted([x for x in df["employee_name"].dropna().unique().tolist()])
        fd = c1.selectbox("Departament", depts)
        fc = c2.selectbox("Celulă", cells)
        fe = c3.selectbox("Angajat", emps)
        view = df.copy()
        if fd != "Toate":
            view = view[view["department_name"] == fd]
        if fc != "Toate":
            view = view[view["cell_name"] == fc]
        if fe != "Toți":
            view = view[view["employee_name"] == fe]
        kpis = performance_kpis(view.to_dict("records"))
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Ore lucrate", ro_number(kpis["hours"], 1), help="Total ore lucrate în intervalul filtrat.")
        k2.metric("Output", ro_number(kpis["output"]), help="Total bucăți produse.")
        k3.metric("Rebuturi", ro_number(kpis["scrap"]), help="Total bucăți rebutate.")
        k4.metric("Productivitate", ro_number(kpis["productivity"], 2), help="Bucăți produse pe oră lucrată.")
        k5.metric("Calitate", f"{ro_number(kpis['quality_pct'], 1)}%", help="Procentul de output fără rebuturi.")

        ui.section_title("Înregistrări", "Toate logurile de performanță pentru filtrele selectate")
        show_table(view, PERFORMANCE_COLS)


# --- Dashboard ---
def page_dashboard(user):
    is_operator = user["role"] == "Operator"
    username = str(user.get("username", "utilizator"))
    if is_operator:
        ui.welcome_hero(
            user,
            f"{ui.greeting()}, {username}",
            "Iată activitatea ta recentă și indicatorii din intervalul selectat.",
        )
    else:
        ui.welcome_hero(
            user,
            "Dashboard performanță",
            "O privire de ansamblu asupra productivității, calității și volumului echipei.",
        )
    with db_session() as conn:
        rows = list_performance_logs(conn, dashboard_user_id=user["id"])
        if not rows:
            if is_operator:
                linked = query_one(conn, "SELECT employee_id FROM users WHERE id = ? AND active = 1", (user["id"],))
                if linked and linked["employee_id"] is not None:
                    ui.empty_state("Nicio activitate", "Nu ai încă înregistrări de performanță.")
                else:
                    ui.empty_state(
                        "Cont neasociat",
                        "Contul tău nu este asociat unui angajat. Cere administratorului să facă asocierea.",
                    )
            else:
                ui.empty_state(
                    "Dashboard-ul așteaptă date",
                    "Adaugă înregistrări de performanță pentru a vedea graficele și indicatorii.",
                )
            return

    view = pd.DataFrame(rows)
    if not is_operator:
        c1, c2 = st.columns(2)
        dept = c1.selectbox("Departament", ["Toate"] + sorted(view["department_name"].dropna().unique().tolist()), key="dash_dept")
        emp = c2.selectbox("Angajat", ["Toți"] + sorted(view["employee_name"].dropna().unique().tolist()), key="dash_emp")
        if dept != "Toate":
            view = view[view["department_name"] == dept]
        if emp != "Toți":
            view = view[view["employee_name"] == emp]

    kpis = performance_kpis(view.to_dict("records"))
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Ore lucrate", ro_number(kpis["hours"], 1), help="Total ore lucrate în intervalul filtrat.")
    k2.metric("Output", ro_number(kpis["output"]), help="Total bucăți produse.")
    k3.metric("Productivitate", ro_number(kpis["productivity"], 2), help="Bucăți produse pe oră lucrată.")
    k4.metric("Calitate", f"{ro_number(kpis['quality_pct'], 1)}%", help="Procentul de output fără rebuturi.")

    if view.empty:
        ui.empty_state("Fără rezultate", "Nu există înregistrări pentru filtrele selectate.")
        return

    work_day = pd.to_datetime(view["work_date"], format="mixed", errors="coerce").dt.date
    by_date = view.groupby(work_day).agg({"output_qty": "sum", "scrap_qty": "sum", "hours_worked": "sum"}).sort_index()
    if not by_date.empty:
        by_date["productivity"] = by_date.apply(lambda r: r["output_qty"] / r["hours_worked"] if r["hours_worked"] else 0, axis=1)
        left, right = st.columns([1.3, 1])
        with left:
            ui.chart_card(
                "Trend output și rebuturi",
                "Volumul zilnic produs, comparat cu rebuturile",
                ui.output_scrap_chart(by_date),
            )
        with right:
            ui.chart_card(
                "Trend productivitate",
                "Bucăți pe oră lucrată, pe zi",
                ui.productivity_chart(by_date),
            )

    if is_operator:
        ui.section_title("Înregistrările mele", "Ultimele loguri de performanță")
        show_table(view, PERFORMANCE_COLS)
        return

    ui.section_title("Performanță pe angajat", "Totaluri și productivitate în intervalul filtrat")
    by_emp = view.groupby("employee_name").agg({"output_qty": "sum", "scrap_qty": "sum", "hours_worked": "sum"}).reset_index()
    by_emp["productivity"] = by_emp.apply(lambda r: r["output_qty"] / r["hours_worked"] if r["hours_worked"] else 0, axis=1)
    left, right = st.columns([1.15, 1])
    with left:
        by_emp_view = by_emp.rename(columns={
            "employee_name": "Angajat", "output_qty": "Output", "scrap_qty": "Rebuturi",
            "hours_worked": "Ore", "productivity": "Productivitate",
        })
        st.dataframe(
            by_emp_view,
            hide_index=True,
            width="stretch",
            column_config={
                "Output": st.column_config.NumberColumn(format="%d"),
                "Rebuturi": st.column_config.NumberColumn(format="%d"),
                "Ore": st.column_config.NumberColumn(format="%.1f"),
                "Productivitate": st.column_config.NumberColumn(format="%.2f"),
            },
        )
    with right:
        ui.chart_card(
            "Productivitate pe angajat",
            "Bucăți pe oră lucrată",
            ui.employee_productivity_chart(by_emp),
        )


# --- Import/Export ---
def page_import(user):
    ui.page_header(
        "Import / Export",
        "Încarcă date din CSV, TXT sau JSON și exportă rapid orice entitate.",
        eyebrow="Date",
    )
    tab1, tab2 = st.tabs(["Import", "Export"])
    with tab1:
        entity = st.selectbox("Tip entitate", list(REQUIRED_FIELDS.keys()))
        st.caption(f"Câmpuri obligatorii: {', '.join(REQUIRED_FIELDS[entity])}")
        uploaded = st.file_uploader("Fișier CSV, TXT sau JSON", type=["csv", "txt", "json"])
        if uploaded:
            name, text = read_uploaded_file(uploaded)
            try:
                df = parse_file(name, text)
            except Exception as e:
                st.error(f"Nu s-a putut citi fișierul: {e}")
                return
            ui.section_title("Previzualizare", f"Primele {min(len(df), 50)} rânduri din fișier")
            st.dataframe(df.head(50), width="stretch")
            errors = validate_import_df(df, entity)
            if errors:
                st.error("Erori de validare:")
                for err in errors[:50]:
                    st.write(f"- {err}")
                if len(errors) > 50:
                    st.write(f"... și încă {len(errors)-50} erori")
            if st.button("Importă date valide", type="primary", disabled=bool(errors)):
                imported, skipped = import_rows(entity, df, user)
                st.success(f"Import finalizat: {imported} importate, {skipped} omise.")
    with tab2:
        with db_session() as conn:
            export_map = {
                "departments": list_departments(conn), "cells": list_cells(conn), "stations": list_stations(conn),
                "employees": list_employees(conn), "skills": list_skills(conn), "employee_skills": list_employee_skills(conn),
                "station_requirements": list_station_requirements(conn), "assignments": list_assignments(conn),
                "performance_logs": list_performance_logs(conn), "training_plans": list_training_plans(conn), "audit_log": list_audit_log(conn),
            }
        ex_entity = st.selectbox("Exportă entitate", list(export_map.keys()))
        ex_df = pd.DataFrame(export_map[ex_entity])
        st.dataframe(ex_df, width="stretch")
        st.download_button(
            "Descarcă CSV",
            ex_df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"{ex_entity}.csv",
            mime="text/csv",
            type="primary",
        )


def import_rows(entity: str, df: pd.DataFrame, user):
    imported = 0
    skipped = 0
    with db_session() as conn:
        dept_by_name = {d["name"]: d["id"] for d in list_departments(conn)}
        cell_by_key = {(c["department_name"], c["name"]): c["id"] for c in list_cells(conn)}
        station_by_key = {(s["department_name"], s["cell_name"], s["name"]): s["id"] for s in list_stations(conn)}
        emp_by_code = {e["code"]: e["id"] for e in list_employees(conn)}
        skill_by_name = {s["name"]: s["id"] for s in list_skills(conn)}
        station_by_name = {s["name"]: s["id"] for s in list_stations(conn)}

        for _, row in df.iterrows():
            r = {k: ("" if pd.isna(v) else str(v).strip()) for k, v in row.to_dict().items()}
            try:
                with conn.transaction():
                    if entity == "departments":
                        insert_row(conn, "departments", {"name": r["name"], "description": r.get("description", ""), "active": int(r.get("active", "1") or 1)})
                    elif entity == "cells":
                        did = dept_by_name.get(r["department_name"])
                        if not did:
                            skipped += 1
                            continue
                        insert_row(conn, "cells", {"department_id": did, "name": r["name"], "description": r.get("description", ""), "active": int(r.get("active", "1") or 1)})
                    elif entity == "stations":
                        cid = cell_by_key.get((r["department_name"], r["cell_name"]))
                        if not cid:
                            skipped += 1
                            continue
                        insert_row(conn, "stations", {"cell_id": cid, "name": r["name"], "description": r.get("description", ""), "active": int(r.get("active", "1") or 1)})
                    elif entity == "employees":
                        insert_row(conn, "employees", {
                            "code": r["code"], "full_name": r["full_name"], "email": r.get("email", ""), "role_title": r.get("role_title", ""),
                            "department_id": dept_by_name.get(r.get("department_name", "")), "cell_id": cell_by_key.get((r.get("department_name", ""), r.get("cell_name", ""))),
                            "hire_date": r.get("hire_date", ""), "status": r.get("status", "activ") or "activ",
                        })
                    elif entity == "skills":
                        insert_row(conn, "skills", {"name": r["name"], "category": r.get("category", ""), "description": r.get("description", ""), "active": int(r.get("active", "1") or 1)})
                    elif entity == "employee_skills":
                        eid = emp_by_code.get(r["employee_code"])
                        sid = skill_by_name.get(r["skill_name"])
                        if not eid or not sid:
                            skipped += 1
                            continue
                        existing = query_one(conn, "SELECT id FROM employee_skills WHERE employee_id=? AND skill_id=?", (eid, sid))
                        data = {"employee_id": eid, "skill_id": sid, "level": int(float(r.get("level", 0))), "target_level": int(float(r.get("target_level", 4))), "evaluated_at": r.get("evaluated_at", ""), "expires_at": r.get("expires_at", ""), "evaluator": r.get("evaluator", ""), "notes": r.get("notes", "")}
                        if existing:
                            update_row(conn, "employee_skills", existing["id"], data)
                        else:
                            insert_row(conn, "employee_skills", data)
                    elif entity == "station_requirements":
                        stid = station_by_name.get(r["station_name"])
                        sid = skill_by_name.get(r["skill_name"])
                        if not stid or not sid:
                            skipped += 1
                            continue
                        existing = query_one(conn, "SELECT id FROM station_requirements WHERE station_id=? AND skill_id=?", (stid, sid))
                        data = {"station_id": stid, "skill_id": sid, "min_level": int(float(r.get("min_level", 0))), "mandatory": int(float(r.get("mandatory", 1)))}
                        if existing:
                            update_row(conn, "station_requirements", existing["id"], data)
                        else:
                            insert_row(conn, "station_requirements", data)
                    elif entity == "assignments":
                        eid = emp_by_code.get(r["employee_code"])
                        stid = station_by_name.get(r["station_name"])
                        if not eid or not stid:
                            skipped += 1
                            continue
                        insert_row(conn, "assignments", {"employee_id": eid, "station_id": stid, "start_date": r["start_date"], "end_date": r.get("end_date", ""), "assigned_by": r.get("assigned_by", user["username"]), "override_reason": r.get("override_reason", ""), "status": r.get("status", "activ")})
                    elif entity == "performance_logs":
                        eid = emp_by_code.get(r["employee_code"])
                        stid = station_by_name.get(r["station_name"])
                        if not eid or not stid:
                            skipped += 1
                            continue
                        insert_row(conn, "performance_logs", {"employee_id": eid, "station_id": stid, "work_date": r["work_date"], "hours_worked": float(r["hours_worked"]), "output_qty": float(r["output_qty"]), "scrap_qty": float(r.get("scrap_qty", 0) or 0), "notes": r.get("notes", "")})
                    elif entity == "training_plans":
                        eid = emp_by_code.get(r["employee_code"])
                        sid = skill_by_name.get(r["skill_name"])
                        if not eid or not sid:
                            skipped += 1
                            continue
                        insert_row(conn, "training_plans", {"employee_id": eid, "skill_id": sid, "current_level": int(float(r.get("current_level", 0))), "target_level": int(float(r["target_level"])), "due_date": r.get("due_date", ""), "status": r.get("status", "planificat"), "notes": r.get("notes", "")})
                    else:
                        skipped += 1
                        continue
                imported += 1
            except (psycopg.IntegrityError, psycopg.DataError, KeyError, ValueError, OverflowError):
                skipped += 1
        log_action(conn, user, "import", entity, "", f"imported={imported}, skipped={skipped}")
    return imported, skipped


# --- Admin ---
def page_admin(user):
    ui.page_header(
        "Administrare",
        "Conturi, roluri și drepturi de acces pentru întreaga platformă.",
        eyebrow="Securitate",
    )
    with db_session() as conn:
        no_employee = "Fără asociere"
        employee_labels = {no_employee: no_employee}
        employee_labels.update({
            employee["id"]: f"{employee['code']} · {employee['full_name']}"
            for employee in list_employees(conn)
        })
        employee_options = list(employee_labels)
        with st.form("add_user"):
            c1, c2, c3 = st.columns(3)
            username = c1.text_input("Username")
            password = c2.text_input("Parolă", type="password")
            role = c3.selectbox("Rol", ROLES)
            selected_employee = c2.selectbox(
                "Angajat asociat", employee_options, format_func=employee_labels.__getitem__,
                help="Pentru rolul Operator, asocierea stabilește ce activitate apare în dashboard.",
            )
            active = c1.checkbox("Activ", value=True)
            if st.form_submit_button("Creează utilizator", type="primary"):
                if not username.strip() or not password:
                    st.error("Username și parola sunt obligatorii.")
                else:
                    try:
                        with conn.transaction():
                            uid = insert_row(conn, "users", {
                                "username": username.strip(), "password_hash": hash_password(password),
                                "role": role,
                                "employee_id": None if selected_employee == no_employee else selected_employee,
                                "active": int(active), "created_at": utc_now(),
                            })
                            log_action(conn, user, "create", "users", uid, username.strip())
                        st.success("Utilizator creat.")
                        rerun_after_save(conn)
                    except Exception as e:
                        st.error(f"Eroare: {e}")

        users = query_all(conn, "SELECT id, username, role, employee_id, active, created_at FROM users ORDER BY username")
        users_by_id = {account["id"]: account for account in users}
        ui.section_title("Asociază un cont existent", "Leagă un utilizator de un profil de angajat")
        selected_id = st.selectbox(
            "Cont utilizator", options=list(users_by_id), index=None,
            format_func=lambda account_id: users_by_id[account_id]["username"],
            placeholder="Alege un cont",
        )
        if selected_id is not None:
            account = users_by_id[selected_id]
            current_employee_id = account["employee_id"]
            current_option = no_employee if current_employee_id is None else current_employee_id
            link_options = employee_options
            if current_option not in employee_labels:
                employee_labels[current_option] = f"Angajat #{current_option}"
                link_options = [*employee_options, current_option]
            with st.form(f"link_user_{selected_id}"):
                link_option = st.selectbox(
                    "Angajat asociat", link_options,
                    index=link_options.index(current_option),
                    format_func=employee_labels.__getitem__,
                    key=f"account_employee_{selected_id}",
                )
                save_link = st.form_submit_button("Salvează asocierea", type="primary")
            linked_id = None if link_option == no_employee else link_option
            if save_link and linked_id != current_employee_id:
                try:
                    with conn.transaction():
                        update_row(conn, "users", selected_id, {"employee_id": linked_id})
                        log_action(conn, user, "update", "users", selected_id, "Asociere cu angajatul actualizată")
                    conn.commit()
                    account["employee_id"] = linked_id
                    st.success("Asocierea a fost salvată.")
                except psycopg.IntegrityError:
                    st.error("Asocierea nu a putut fi salvată. Reîncarcă pagina și selectează un angajat existent.")

        if len(employee_options) == 1:
            st.caption("Adaugă întâi un angajat în secțiunea «Angajați» ca să îl poți asocia unui cont.")
        ui.section_title("Conturi existente", "Utilizatori, roluri și starea contului")
        accounts = pd.DataFrame(users)
        if not accounts.empty:
            accounts["Angajat asociat"] = [
                no_employee if account["employee_id"] is None else
                employee_labels.get(account["employee_id"], f"Angajat #{account['employee_id']}")
                for account in users
            ]
            accounts = accounts.drop(columns="employee_id")
            accounts["active"] = accounts["active"].map(lambda value: "Activ" if int(value or 0) else "Inactiv")
            accounts["created_at"] = pd.to_datetime(
                accounts["created_at"], errors="coerce", utc=True
            ).dt.strftime("%d.%m.%Y %H:%M")
            accounts = accounts.rename(columns={
                "username": "Utilizator", "role": "Rol", "active": "Stare",
                "created_at": "Creat la",
            })
            st.dataframe(accounts, width="stretch", hide_index=True)
        ui.section_title("Matrice permisiuni pe rol", "Rezumatul drepturilor de acces")
        permission_rows = []
        for role_name in ROLES:
            permission_rows.append([
                f'<span class="sm-cell-strong">{html.escape(role_name)}</span>',
                ui.badge("Da", "success") if role_name in {"Admin", "Manager"} else ui.badge("Nu", "neutral"),
                ui.badge("Da", "success") if role_name in {"Admin", "Manager", "Team Lead", "HR/Training"} else ui.badge("Nu", "neutral"),
                ui.badge("Da", "success") if role_name in {"Admin", "Manager", "Team Lead"} else ui.badge("Nu", "neutral"),
                ui.badge("Da", "success") if role_name in {"Admin", "Manager", "Team Lead"} else ui.badge("Nu", "neutral"),
                ui.badge("Da", "success") if role_name in {"Admin", "Manager"} else ui.badge("Nu", "neutral"),
                ui.badge("Da", "success") if role_name == "Admin" else ui.badge("Nu", "neutral"),
                ui.badge("Da", "success") if role_name in {"Admin", "Auditor", "Manager"} else ui.badge("Nu", "neutral"),
            ])
        st.markdown(
            ui.table(
                ["Rol", "Organizație", "Angajați/Skill", "Alocări", "Performanță", "Import", "Administrare", "Audit"],
                permission_rows,
            ),
            unsafe_allow_html=True,
        )


# --- Audit ---
def page_audit(user):
    ui.page_header(
        "Audit Log",
        "Trasabilitatea completă a acțiunilor din sistem, în ordine cronologică.",
        eyebrow="Trasabilitate",
    )
    with db_session() as conn:
        rows = list_audit_log(conn, limit=300)
    if not rows:
        ui.empty_state("Jurnal gol", "Acțiunile utilizatorilor vor apărea aici pe măsură ce sunt efectuate.")
        return
    action_tones = {
        "create": "success", "update": "info", "upsert": "info", "import": "teal",
        "login": "neutral", "approve": "success", "reject": "danger",
        "delete": "danger", "seed": "indigo",
    }
    table_rows = []
    for row in rows:
        created = pd.to_datetime(row.get("created_at"), errors="coerce", utc=True)
        created_text = created.strftime("%d.%m.%Y %H:%M") if pd.notna(created) else html.escape(str(row.get("created_at", "")))
        action = str(row.get("action", ""))
        table_rows.append([
            f'<span class="sm-cell-muted">{created_text}</span>',
            html.escape(str(row.get("username", ""))),
            ui.badge(action or "—", action_tones.get(action, "neutral")),
            f'<span class="sm-cell-strong">{html.escape(str(row.get("entity", "")))}</span>',
            html.escape(str(row.get("entity_id", "") or "—")),
            html.escape(str(row.get("details", "") or "—")),
        ])
    st.markdown(
        ui.table(["Data", "Utilizator", "Acțiune", "Entitate", "ID", "Detalii"], table_rows),
        unsafe_allow_html=True,
    )


# --- My profile ---
def page_my_profile(user):
    now = datetime.now().astimezone()
    today = now.date()
    ui.welcome_hero(
        user,
        "Profilul meu",
        "Gestionează datele personale și verifică informațiile contului tău.",
    )
    st.caption(f"Data și ora locală la afișare: {now:%d.%m.%Y, %H:%M:%S}")

    user_id = user["id"]
    with db_session() as conn:
        profile = get_user_profile(conn, user_id)
    if profile is None:
        st.error("Profilul nu este disponibil pentru acest cont.")
        return

    saved_birth_date = profile["birth_date"]
    ui.section_title("Date personale", "Informațiile sunt folosite doar în cadrul organizației")
    with st.form("my_profile"):
        full_name = st.text_input("Nume complet", value=profile["full_name"])
        birth_date = st.date_input(
            "Data nașterii", value=saved_birth_date,
            min_value=date(1900, 1, 1), max_value=today, format="DD/MM/YYYY",
        )
        home_address = st.text_area("Adresa locuinței", value=profile["home_address"])
        email = st.text_input("Adresa de e-mail", value=profile["email"])
        submitted = st.form_submit_button("Salvează profilul", type="primary")

    if submitted:
        email = email.strip()
        if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            st.error("Introdu o adresă de e-mail validă.")
        elif birth_date and birth_date > today:
            st.error("Data nașterii nu poate fi în viitor.")
        else:
            with db_session() as conn:
                saved = save_user_profile(
                    conn, user_id, full_name.strip(), birth_date, home_address.strip(), email,
                )
                if saved:
                    log_action(conn, user, "update", "user_profiles", user_id)
            if saved:
                saved_birth_date = birth_date
                st.success("Profilul a fost salvat.")
            else:
                st.error("Profilul nu a putut fi salvat pentru acest cont.")

    if saved_birth_date:
        birthday_pending = (today.month, today.day) < (saved_birth_date.month, saved_birth_date.day)
        age = today.year - saved_birth_date.year - birthday_pending
        st.caption(f"Vârstă: {age} ani")
    else:
        st.caption("Vârsta se afișează după ce salvezi data nașterii.")


def leave_period(request: dict) -> str:
    start = request["start_date"]
    end = request["end_date"]
    if start == end:
        return f"{start:%d.%m.%Y}"
    return f"{start:%d.%m.%Y} – {end:%d.%m.%Y}"


def read_leave_messages(user_id: int, request_ids: list[int]) -> None:
    with db_session() as conn:
        mark_leave_decisions_read(conn, user_id, request_ids)


def render_employee_leave(user) -> None:
    user_id = user["id"]
    with st.container(border=True):
        ui.card_head("Cerere nouă de concediu", "Trimite o solicitare administratorului")
        first, last = st.columns(2)
        start = first.date_input("Prima zi", value=date.today(), format="DD/MM/YYYY")
        end = last.date_input("Ultima zi (opțional)", value=None, format="DD/MM/YYYY")
        st.caption("Pentru o singură zi, lasă câmpul «Ultima zi» necompletat.")
        reason = st.radio("Motivul concediului", ("Motiv personal", "Alt motiv"), horizontal=True)
        if reason == "Alt motiv":
            reason = st.text_area("Scrie motivul concediului").strip()
        if st.button("Trimite cererea", type="primary"):
            end = end or start
            if not start or end < start:
                st.error("Selectează prima zi. Ultima zi nu poate fi înaintea primei zile.")
            elif not reason:
                st.error("Scrie motivul concediului înainte de a trimite cererea.")
            else:
                with db_session() as conn:
                    request = request_leave(conn, user_id, start, end, reason)
                    if request:
                        log_action(conn, user, "create", "leave_requests", request["id"], "Cerere de concediu trimisă")
                if request:
                    st.success("Cererea a fost trimisă administratorului.")
                else:
                    st.warning("Cererea nu a fost trimisă. Verifică dacă ai deja o cerere în așteptare sau aprobată pentru aceleași date.")

    with db_session() as conn:
        requests = list_user_leave_requests(conn, user_id)
    ui.section_title("Mesaje despre cereri", "Deciziile administratorului apar aici")
    unread = []
    for request in requests:
        if request["status"] == "pending" or request["decision_read_at"] is not None:
            continue
        unread.append(request["id"])
        period = leave_period(request)
        if request["status"] == "approved":
            st.success(f"Cererea ta de concediu pentru {period} a fost aprobată.")
        else:
            st.warning(f"Cererea ta de concediu pentru {period} a fost respinsă.")
            if request["rejection_reason"]:
                st.text(f"Motivul respingerii: {request['rejection_reason']}")
    if unread:
        st.button("Marchează mesajele ca citite", on_click=read_leave_messages, args=(user_id, unread))
    else:
        st.caption("Nu ai mesaje necitite.")

    ui.section_title("Cererile mele", "Istoricul solicitărilor de concediu")
    if requests:
        rows = [
            [
                f'<span class="sm-cell-strong">{html.escape(leave_period(request))}</span>',
                ui.badge(LEAVE_STATUS_LABELS[request["status"]], LEAVE_STATUS_TONES[request["status"]]),
                html.escape(request["request_reason"] or "Nespecificat"),
                html.escape(request["rejection_reason"] or "—"),
            ]
            for request in requests
        ]
        st.markdown(
            ui.table(["Perioadă", "Stare", "Motivul concediului", "Motivul respingerii"], rows),
            unsafe_allow_html=True,
        )
    else:
        ui.empty_state("Nicio cerere", "Nu ai trimis încă nicio cerere de concediu.")


def render_admin_leave(user) -> None:
    admin_id = user["id"]
    with db_session() as conn:
        requests = list_leave_requests_for_review(conn, admin_id)
    pending = {request["id"]: request for request in requests if request["status"] == "pending"}

    feedback = st.session_state.pop(f"leave_review_feedback_{admin_id}", None)
    if feedback:
        st.success(feedback)
    ui.section_title("Cereri în așteptare", "Soluționează solicitările echipei")
    if pending:
        labels = {
            request_id: f"#{request_id} · {request['full_name'] or request['username']} "
            f"(@{request['username']}) · {leave_period(request)}"
            for request_id, request in pending.items()
        }
        request_id = st.selectbox(
            "Cerere de concediu", options=list(pending), index=None,
            format_func=labels.__getitem__, placeholder="Selectează o cerere",
        )
        if request_id is not None:
            request_reason = pending[request_id]["request_reason"] or "Nespecificat"
            st.text(f"Motivul concediului: {request_reason}")
            with st.form(f"review_leave_{request_id}"):
                rejection_reason = st.text_area(
                    "Motivul respingerii", help="Obligatoriu doar dacă respingi cererea.",
                ).strip()
                approve, reject = st.columns(2)
                approved = approve.form_submit_button("Aprobă cererea", type="primary")
                rejected = reject.form_submit_button("Respinge cererea")
            if rejected and not rejection_reason:
                st.error("Scrie motivul înainte de a respinge cererea.")
            elif approved or rejected:
                with db_session() as conn:
                    reviewed = review_leave_request(conn, request_id, admin_id, approved, rejection_reason)
                    if reviewed:
                        action = "approve" if approved else "reject"
                        log_action(conn, user, action, "leave_requests", request_id)
                if reviewed:
                    decision = "aprobată" if approved else "respinsă"
                    st.session_state[f"leave_review_feedback_{admin_id}"] = f"Cererea #{request_id} a fost {decision}."
                    st.rerun()
                st.warning("Cererea nu mai poate fi soluționată. Actualizează lista.")
    else:
        st.info("Nu există cereri în așteptare.")

    ui.section_title("Toate cererile", "Istoric complet al solicitărilor")
    if requests:
        rows = [
            [
                f'<span class="sm-cell-muted">#{request["id"]}</span>',
                html.escape(request["username"]),
                html.escape(request["full_name"] or "—"),
                html.escape(leave_period(request)),
                ui.badge(LEAVE_STATUS_LABELS[request["status"]], LEAVE_STATUS_TONES[request["status"]]),
                html.escape(request["request_reason"] or "Nespecificat"),
                html.escape(request["rejection_reason"] or "—"),
            ]
            for request in requests
        ]
        st.markdown(
            ui.table(
                ["Cerere", "Utilizator", "Nume complet", "Perioadă", "Stare", "Motivul concediului", "Motivul respingerii"],
                rows,
            ),
            unsafe_allow_html=True,
        )
    else:
        ui.empty_state("Nicio cerere", "Nu a fost trimisă nicio cerere de concediu.")


def page_leave(user) -> None:
    ui.page_header(
        "Concedii",
        "Gestionează cererile de concediu și deciziile administrative.",
        eyebrow="Resurse umane",
    )
    st.button("↻  Actualizează lista")
    if user["role"] == "Admin":
        render_admin_leave(user)
    else:
        render_employee_leave(user)


def main():
    ui.inject_styles()
    try:
        init_app()
    except psycopg.OperationalError:
        st.error("Conexiunea la PostgreSQL a eșuat. Verifică dacă serverul este pornit și dacă setările din .env sunt corecte.")
        return
    user = require_login()
    page = sidebar(user)
    if not can_access(user["role"], page):
        st.error("Nu ai permisiuni pentru această pagină.")
        return
    routes = {
        "dashboard": page_dashboard,
        "organization": page_organization,
        "employees": page_employees,
        "skills": page_skills,
        "assignments": page_assignments,
        "performance": page_performance,
        "import": page_import,
        "leave": page_leave,
        "admin": page_admin,
        "audit": page_audit,
        "my_profile": page_my_profile,
    }
    routes[page](user)
    ui.footer()


if __name__ == "__main__":
    main()

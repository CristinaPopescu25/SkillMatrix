# SkillMatrix – Employee Qualification & Performance Management System

Aplicație MVP pentru gestionarea calificărilor, polivalenței și performanței angajaților, adaptabilă mediilor industriale și logistice.

## Obiective acoperite

- Configurare departamente, celule și stații.
- Profiluri individuale angajați.
- Repartizare operatori pe stații în funcție de calificări (cu verificare eligibilitate și override justificat).
- Monitorizare timp lucrat, productivitate și calitate.
- Dashboard cu grafice și statistici.
- Evaluare calificări, polivalență și progres instruire.
- Import manual/CSV/TXT/JSON și export CSV.
- Administrare utilizatori și drepturi de acces (RBAC) + audit log.

## Structură proiect

```text
.
├── app.py                      # UI Streamlit (SkillMatrix)
├── skillmatrix_db.py           # Schema PostgreSQL, interogări și logică business
├── skillmatrix_auth.py         # Autentificare, hash parole, RBAC
├── skillmatrix_import.py       # Parser/validare CSV/TXT/JSON
├── migrate_sqlite.py           # Migrare opțională din baza SQLite veche
├── .env.example                # Setările conexiunii PostgreSQL
├── requirements.txt
├── run.bat
├── docs/
│   ├── Obiective.md
│   ├── SRD.md
│   ├── SRS.md
│   ├── Scenarii_Test.md
│   ├── Rezultate_Intermediare.md
│   ├── Activitati_Roluri.md
│   └── Grafic_Implementare.md
└── tests/
    └── test_skillmatrix.py
```

## Instalare de la zero (Windows / PowerShell)

1. Instalează **Python 3.13 (64-bit)** de la [python.org](https://www.python.org/downloads/windows/) și bifează **Add python.exe to PATH**. Dacă este instalat deja, poți verifica cu `python --version`.
2. Instalează **PostgreSQL 18 (64-bit)** de la [postgresql.org/download/windows](https://www.postgresql.org/download/windows/). În instalator păstrează **PostgreSQL Server** și **Command Line Tools**, setează o parolă pentru utilizatorul `postgres` și păstrează portul `5432`. pgAdmin și Stack Builder sunt opționale. Instalatorul pornește serverul ca serviciu Windows.
3. Creează rolul aplicației și baza de date. Deschide PowerShell și conectează-te cu parola `postgres` de la pasul anterior:

   ```powershell
   & "$env:ProgramFiles\PostgreSQL\18\bin\psql.exe" -h 127.0.0.1 -p 5432 -U postgres -d postgres
   ```

   În consola `psql`, rulează:

   ```sql
   CREATE ROLE skillmatrix_app LOGIN;
   \password skillmatrix_app
   CREATE DATABASE skillmatrix OWNER skillmatrix_app;
   \q
   ```

   `\password` cere parola utilizatorului `skillmatrix_app` de două ori, fără să o afișeze.

4. În PowerShell, din directorul proiectului, creează mediul Python și fișierul de configurare:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   notepad .env
   ```

   Completează `PGPASSWORD` cu parola rolului `skillmatrix_app`. Dacă parola conține spații sau `#`, pune valoarea între ghilimele. `PGHOST`, `PGPORT`, `PGDATABASE` și `PGUSER` sunt deja configurate pentru pașii de mai sus. Păstrează `.env` doar pe calculatorul tău.

5. Dacă ai o bază SQLite existentă, migreaz-o **înainte de prima pornire a aplicației**:

   ```powershell
   .\.venv\Scripts\python.exe migrate_sqlite.py
   ```

   Comanda copiază `skillmatrix.db` în baza configurată în `.env`, păstrează conturile și ID-urile și lasă fișierul SQLite intact. Pentru alt fișier, transmite calea ca argument. Destinația trebuie să fie goală.

6. Rulează `.\run.bat` și deschide [http://localhost:8501](http://localhost:8501). Aplicația creează tabelele lipsă la pornire.

### Pornirea serverului PostgreSQL portabil

Dacă PostgreSQL a fost configurat pentru utilizatorul curent în `%LOCALAPPDATA%\SkillMatrix\PostgreSQL`, pornește-l după repornirea calculatorului, înainte de `.\run.bat`:

```powershell
$pg = "$env:LOCALAPPDATA\SkillMatrix\PostgreSQL"
& "$pg\pgsql\bin\pg_ctl.exe" -D "$pg\data" -l "$pg\server.log" -o "-h 127.0.0.1 -p 5432" -w start
.\run.bat
```

La instalarea portabilă, parola rolului aplicației se află în `.env`. Dacă instalarea a creat `postgres-admin.xml` în directorul PostgreSQL, acesta conține acreditările rolului `postgres`, criptate pentru contul Windows care a făcut instalarea. Le poți încărca în PowerShell cu `Import-Clixml "$pg\postgres-admin.xml"` când ai nevoie de acces administrativ.

## Cont implicit MVP

- **Utilizator:** `admin`
- **Parolă:** `admin123`

> Schimbă parola implicită pentru orice utilizare reală.

## Import date

Formate acceptate: `.csv`, `.txt`, `.json`.

Entități suportate: departamente, celule, stații, angajați, skill-uri, skill-uri angajați, cerințe stații, alocări, loguri performanță, planuri instruire.

Importul validează câmpurile obligatorii și raportează erorile pe rând. Datele sunt importate în PostgreSQL.

## Teste

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Documentație livrabilă

Documentele cerute se află în folderul `docs/`:
- Obiective generale și specifice
- SRD & SRS
- Scenarii de test
- Rezultate intermediare
- Activități pe roluri
- Grafic de implementare

## Publicare pe GitHub

Repo-ul local este pregătit pentru commit. Pentru publicare într-un repo nou:

```powershell
git add .
git commit -m "Add SkillMatrix MVP and documentation"
# creează un repo gol pe GitHub, apoi:
git remote add skillmatrix https://github.com/<user>/SkillMatrix.git
git push -u skillmatrix HEAD:main
```

Dacă vrei să folosești remote-ul existent, înlocuiește URL-ul corespunzător. Verifică înainte de push că nu suprascrii un proiect diferit.

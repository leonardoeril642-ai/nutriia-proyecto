{\rtf1\ansi\ansicpg1252\cocoartf2709
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww25400\viewh13000\viewkind0
\pard\tx720\tx1440\tx2160\tx2880\tx3600\tx4320\tx5040\tx5760\tx6480\tx7200\tx7920\tx8640\pardirnatural\partightenfactor0

\f0\fs24 \cf0 from flask import Flask, render_template, request, redirect, url_for, session\
import sqlite3\
import os\
\
app = Flask(__name__)\
app.secret_key = os.environ.get('SECRET_KEY', 'un_secreto_local_gratis_y_seguro_123')\
DB_FILE = 'database.db'\
\
def init_db():\
    with sqlite3.connect(DB_FILE) as conn:\
        cursor = conn.cursor()\
        cursor.execute('''\
            CREATE TABLE IF NOT EXISTS usuarios (\
                id INTEGER PRIMARY KEY AUTOINCREMENT,\
                nombre TEXT NOT NULL,\
                altura REAL NOT NULL,\
                region TEXT NOT NULL\
            )\
        ''')\
        cursor.execute('''\
            CREATE TABLE IF NOT EXISTS historial (\
                id INTEGER PRIMARY KEY AUTOINCREMENT,\
                usuario_id INTEGER,\
                peso REAL NOT NULL,\
                imc REAL NOT NULL,\
                dieta_sugerida TEXT,\
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,\
                FOREIGN KEY(usuario_id) REFERENCES usuarios(id)\
            )\
        ''')\
        conn.commit()\
\
ALIMENTOS = \{\
    "andina": \{\
        "carbos": ["Quinua", "Kiwicha"],\
        "proteinas": ["Tarwi", "Trucha"]\
    \},\
    "costa": \{\
        "carbos": ["Camote", "Yuca"],\
        "proteinas": ["Pescado azul", "Pollo"]\
    \},\
    "selva": \{\
        "carbos": ["Pl\'e1tano bellaco", "Yuca"],\
        "proteinas": ["Paiche", "Cecina"]\
    \}\
\}\
\
def generar_guia_ia_mejorada(imc, region):\
    region_norm = region.lower().strip()\
    if region_norm not in ALIMENTOS:\
        region_norm = "costa" \
    \
    alimentos_reg = ALIMENTOS[region_norm]\
    \
    if imc < 18.5:\
        estado = "Bajo peso (Ganancia Muscular)"\
        detalles = f"Aumenta carbohidratos como \{alimentos_reg['carbos'][0]\} y prote\'ednas como \{alimentos_reg['proteinas'][0]\}."\
    elif 18.5 <= imc < 25.0:\
        estado = "Peso saludable (Balanceado)"\
        detalles = f"Consume \{alimentos_reg['carbos'][0]\} para energ\'eda estable y prote\'ednas de calidad."\
    else:\
        estado = "Sobrepeso / Obesidad (Control de peso)"\
        detalles = f"Prioriza prote\'ednas como \{alimentos_reg['proteinas'][0]\} y modera porciones de \{alimentos_reg['carbos'][0]\}."\
\
    return f"Estado: \{estado\}. Recomendaci\'f3n: \{detalles\}"\
\
@app.route('/')\
def index():\
    if 'usuario_id' in session:\
        with sqlite3.connect(DB_FILE) as conn:\
            cursor = conn.cursor()\
            cursor.execute("SELECT * FROM usuarios WHERE id = ?", (session['usuario_id'],))\
            user = cursor.fetchone()\
            if user:\
                cursor.execute("SELECT peso, imc, dieta_sugerida, fecha FROM historial WHERE usuario_id = ? ORDER BY fecha DESC", (session['usuario_id'],))\
                historial = cursor.fetchall()\
                # Aqu\'ed llamamos al archivo html del panel\
                return render_template('dashboard.html', user=user, historial=historial)\
    # Aqu\'ed llamamos al archivo html del registro\
    return render_template('index.html')\
\
@app.route('/registro', methods=['POST'])\
def registro():\
    nombre = request.form['nombre']\
    altura = float(request.form['altura'])\
    peso = float(request.form['peso'])\
    region = request.form['region'].lower().strip()\
    \
    imc = round(peso / (altura ** 2), 1)\
    dieta = generar_guia_ia_mejorada(imc, region)\
    \
    with sqlite3.connect(DB_FILE) as conn:\
        cursor = conn.cursor()\
        cursor.execute("INSERT INTO usuarios (nombre, altura, region) VALUES (?, ?, ?)", (nombre, altura, region))\
        usuario_id = cursor.lastrowid\
        cursor.execute("INSERT INTO historial (usuario_id, peso, imc, dieta_sugerida) VALUES (?, ?, ?, ?)", (usuario_id, peso, imc, dieta))\
        conn.commit()\
        \
    session['usuario_id'] = usuario_id\
    return redirect(url_for('index'))\
\
@app.route('/logout')\
def logout():\
    session.clear()\
    return redirect(url_for('index'))\
\
if __name__ == '__main__':\
    init_db()\
    app.run(host='0.0.0.0', port=5000, debug=True)}
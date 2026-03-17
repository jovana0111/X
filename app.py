from flask import Flask, render_template
import pandas as pd
import os

app = Flask(__name__)

@app.route('/')
def index():
    tweets = []
    resumen = "Aún no hay datos analizados hoy."
    
    # Leer el nuevo archivo de reporte
    if os.path.exists('reporte_diario.csv'):
        try:
            df = pd.read_csv('reporte_diario.csv')
            tweets = df.to_dict('records')
            
            # Crear un mini "resumen inteligente" general
            resumen = f"☀️ ¡Buenos días! Mientras no estabas, en las últimas 8 horas identificamos {len(tweets)} publicaciones relevantes en tu feed. "
            
            if len(tweets) > 0:
                # Buscar el autor con más tweets
                from collections import Counter
                autores = [t['Autor'] for t in tweets]
                autor_frecuente = Counter(autores).most_common(1)[0][0]
                resumen += f"El usuario que más ha estado publicando contenido es '{autor_frecuente}'."
            else:
                resumen += "Tu feed ha estado increíblemente tranquilo esta noche."
                
        except Exception as e:
            print(f"Error leyendo el CSV: {e}")
            
    return render_template('index.html', tweets=tweets, resumen=resumen)

if __name__ == '__main__':
    print("Iniciando aplicación web...")
    app.run(debug=True)

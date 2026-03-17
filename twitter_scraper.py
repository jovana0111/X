from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from datetime import datetime, timedelta, timezone
import pandas as pd

# CONFIGURACIÓN DEL NAVEGADOR
options = webdriver.ChromeOptions()
options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")

print("Intentando conectar con tu navegador Chrome...")
try:
    driver = webdriver.Chrome(options=options)
    print("¡Conexión exitosa!")
except Exception as e:
    print("ERROR de Conexión.")
    print("Asegúrate de haber ejecutado el comando de Chrome con --remote-debugging-port=9222")
    exit(1)

# IR DIRECTO AL FEED DE "SIGUIENDO" (FOLLOWING)
url_home = "https://x.com/home"
print(f"Navegando a tu Feed de 'Siguiendo': {url_home}")
driver.get(url_home)

time.sleep(4)
print("Asegurando que estamos en la pestaña 'Siguiendo'...")
try:
    # Intentamos hacer clic en la pestaña "Siguiendo" para salir de "Para ti"
    following_tab = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.XPATH, '//a[@role="tab"]//span[contains(text(), "Siguiendo") or contains(text(), "Following")]'))
    )
    following_tab.click()
    print("¡Pestaña 'Siguiendo' activada!")
except Exception as e:
    print("No se encontró la pestaña 'Siguiendo', es posible que ya estés en ella.")

print("Esperando a que carguen los resultados...")
time.sleep(6) # Tiempo para asegurar que carguen

print("Extrayendo tweets de las últimas 8 horas (Mientras dormías)...")
tweets_encontrados = []
textos_vistos = set() # Para evitar duplicados en vivo
tiempo_limite = datetime.now(timezone.utc) - timedelta(hours=8)
alcanzo_limite = False

# Hacemos scroll máximo 40 veces para intentar capturar 8 horas (depende de cuántos sigas)
for i in range(40):
    if alcanzo_limite:
        break
        
    tweets = driver.find_elements(By.XPATH, '//article[@data-testid="tweet"]')
    
    for tweet in tweets:
        try:
            # 1. Extraer el tiempo primero para saber si seguimos
            tiempo_elemento = tweet.find_elements(By.XPATH, './/time')
            if not tiempo_elemento:
                continue
                
            fecha_str = tiempo_elemento[0].get_attribute('datetime')
            # El formato en Twitter es ISO: "2024-03-12T15:30:00.000Z"
            fecha_tweet = datetime.strptime(fecha_str, "%Y-%m-%dT%H:%M:%S.000Z").replace(tzinfo=timezone.utc)
            
            # Si el tweet es más viejo que 30 min, marcamos que ya llegamos al límite
            if fecha_tweet < tiempo_limite:
                alcanzo_limite = True
                continue # Saltamos este tweet viejo
                
            # 2. Extraer el texto
            texto_elemento = tweet.find_elements(By.XPATH, './/div[@data-testid="tweetText"]')
            texto = texto_elemento[0].text if texto_elemento else ""
            
            # Omitir si no hay texto o ya lo vimos en un scroll anterior
            if not texto or texto in textos_vistos:
                continue
                
            textos_vistos.add(texto)
                
            # 3. Extraer el Autor
            autor_elemento = tweet.find_elements(By.XPATH, './/div[@data-testid="User-Name"]//span')
            autor = autor_elemento[0].text if autor_elemento else "Usuario de X"
            
            # Calcular hace cuánto fue (horas y minutos en lugar de solo minutos)
            minutos_atras = int((datetime.now(timezone.utc) - fecha_tweet).total_seconds() / 60)
            if minutos_atras > 60:
                horas = minutos_atras // 60
                mins = minutos_atras % 60
                tiempo_relativo = f"hace {horas}h y {mins}m"
            else:
                tiempo_relativo = f"hace {minutos_atras} min" if minutos_atras > 0 else "ahora mismo"
            
            tweets_encontrados.append({
                'Autor': autor,
                'Tiempo': tiempo_relativo,
                'Texto': texto,
                'FechaOriginal': fecha_tweet # guardamos para ordenar luego
            })
        except Exception as e:
            continue
            
    if not alcanzo_limite:
        # Hacer scroll para cargar más
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)

print("Procesando datos...")
df = pd.DataFrame(tweets_encontrados)

if not df.empty:
    # Ordenar por fecha (los más nuevos arriba)
    df = df.sort_values(by='FechaOriginal', ascending=False)
    # Ya no necesitamos la columna técnica para el CSV
    df = df.drop(columns=['FechaOriginal'])
    df.to_csv('reporte_diario.csv', index=False, encoding='utf-8-sig')
    print(f"\n¡Listo! Se guardaron {len(df)} tweets de tu feed de las últimas 8 horas.")
else:
    # Crear un CSV vacío con las columnas correctas para evitar errores en la web
    pd.DataFrame(columns=['Autor', 'Tiempo', 'Texto']).to_csv('reporte_diario.csv', index=False)
    print("\n¡Vaya! En las últimas 8 horas no hubo ningún tweet nuevo en tu feed.")

print("Ve a tu aplicación web web en localhost:5000 para ver el reporte.")

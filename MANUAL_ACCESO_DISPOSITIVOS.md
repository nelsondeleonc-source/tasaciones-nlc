# Manual de Acceso · Control de Tasaciones NLC App

## 📱 Acceso desde Android, iOS y Windows

La app está en tu **computadora Windows** y se puede acceder desde otros dispositivos.

---

## ✅ OPCIÓN 1: Red Local (Mismo WiFi) - RECOMENDADO

### Requisitos
- Todos los dispositivos en la **misma red WiFi**
- Windows corriendo el servidor Flask
- Sin internet requerido (funciona offline)

### Pasos

#### 1️⃣ Obtén la IP local de tu Windows

**En PowerShell/CMD:**
```bash
ipconfig
```

Busca la línea que dice:
```
IPv4 Address. . . . . . . . . . : 192.168.X.X
```
O similar (`192.168.1.100`, `10.0.0.50`, etc.)

#### 2️⃣ Inicia el servidor en Windows

```bash
cd "C:\Users\Diaz Melo\Desktop\tasaciones-nlc-APP"
python app.py
```

Debes ver:
```
[INICIO] Control de Tasaciones · NLC
[URL] Abre: http://localhost:5000
* Running on http://127.0.0.1:5000
```

#### 3️⃣ Accede desde Android/iOS/otra Windows

**En el navegador del otro dispositivo**, ve a:
```
http://TU_IP_LOCAL:5000
```

**Ejemplos:**
- `http://192.168.1.100:5000`
- `http://10.0.0.50:5000`
- `http://192.168.X.X:5000` ← (reemplaza X.X con tu IP)

---

## 📊 Tabla de Referencia Rápida

| Dispositivo | URL | Requisitos |
|---|---|---|
| **Windows (servidor)** | `http://localhost:5000` | — |
| **Android (mismo WiFi)** | `http://192.168.X.X:5000` | WiFi conectado |
| **iOS (mismo WiFi)** | `http://192.168.X.X:5000` | WiFi conectado |
| **Otra Windows (red local)** | `http://192.168.X.X:5000` | Mismo WiFi |

---

## 🔍 Cómo Encontrar tu IP Local Rápido

### Windows (PowerShell)
```bash
ipconfig | findstr "IPv4"
```

### Windows (CMD simple)
```bash
ipconfig
```
Busca `IPv4 Address` bajo tu adaptador WiFi.

### Android
1. Abre **Configuración**
2. **Red** → **WiFi**
3. Toca el WiFi conectado
4. Mira "Gateway" o "Router" (es similar a tu IP, pero termina en .1)
5. Tu IP es algo como `192.168.1.XXX`

### iOS
1. **Configuración** → **WiFi**
2. Toca el ℹ️ (info) de tu WiFi
3. Mira "Router" (es la puerta de enlace)
4. Tu IP está en rango similar: `192.168.1.XXX`

---

## 🌐 OPCIÓN 2: Acceso desde Internet (Fuera de la Red)

Si quieres acceder desde **fuera de tu red WiFi** (en la calle, desde otra ciudad), necesitas:

### Opción A: Port Forwarding (Avanzado)
1. Accede a tu **router** (192.168.1.1 o similar)
2. Busca **Port Forwarding**
3. Redirige puerto 5000 a tu IP local
4. Accede desde `http://TU_IP_PUBLICA:5000`

⚠️ **Riesgos:** Expone tu app a internet. No recomendado para datos sensibles.

### Opción B: ngrok (Fácil y Seguro) - RECOMENDADO
Usa un túnel seguro que genera un link público.

#### Instalar ngrok
1. Descarga desde https://ngrok.com/download
2. Descomprime en una carpeta
3. En PowerShell, ve a esa carpeta

#### Usar ngrok
```bash
ngrok http 5000
```

Verás:
```
Forwarding    https://abc123.ngrok.io -> http://localhost:5000
```

Ese link (`https://abc123.ngrok.io`) funciona desde **cualquier dispositivo con internet**.

---

## 📲 Pruebas Rápidas

### Android - Chrome
1. Abre **Chrome**
2. Barra de direcciones: `http://192.168.X.X:5000`
3. Enter

### iOS - Safari
1. Abre **Safari**
2. Barra de direcciones: `http://192.168.X.X:5000`
3. Ir

### Otra Windows
1. Abre navegador (Chrome, Edge, Firefox)
2. `http://192.168.X.X:5000`
3. Enter

---

## ⚠️ Problemas Comunes

### "No se puede conectar"
- ✅ Verifica que el **servidor Flask siga corriendo** en Windows
- ✅ Verifica que todos estén en **el mismo WiFi**
- ✅ Verifica que usaste la **IP local correcta**
- ✅ Intenta `http://IP:5000` (sin `localhost`)

### "Conexión rechazada"
- Probablemente **firewall de Windows** bloquea el puerto 5000
- Solución: Abre PowerShell como Admin y corre:
```bash
netsh advfirewall firewall add rule name="Flask 5000" dir=in action=allow protocol=tcp localport=5000
```

### "¿Es HTTPS o HTTP?"
- Es **HTTP** (no seguro, pero funciona en red local)
- En iOS/Android a veces avisa sobre "conexión insegura" — **es normal para red local**

### ¿La BD se sincroniza?
- **NO automáticamente**
- Usa **Exportar JSON** desde un dispositivo e **Importar** en otro
- Todos escriben en la misma BD de Windows (si acceden simultáneamente)

---

## 🎯 Flujo Típico (Recomendado)

1. **En casa/oficina (red local):**
   - Todos en el mismo WiFi
   - Abren `http://192.168.X.X:5000` en móvil/tablet
   - Trabajan en tiempo real

2. **Fuera (internet):**
   - Usa ngrok si necesitas acceso remoto
   - O copia los datos: Exporta JSON, sincroniza manualmente

---

## 📋 Checklist Antes de Compartir

- [ ] Servidor Flask corriendo: `python app.py`
- [ ] Encontraste tu IP local: `ipconfig | findstr "IPv4"`
- [ ] Todos en el mismo WiFi
- [ ] Prueba: `http://TU_IP:5000` desde otro dispositivo
- [ ] Firewall permite puerto 5000 (si falla, ve "Problemas Comunes")

---

## 💡 Ejemplo Práctico

**Escenario:** Trabajas en campo (Android), servidor en oficina (Windows)

1. **Windows (Oficina):**
   ```bash
   ipconfig
   # → IPv4: 192.168.1.50
   cd "C:\Users\Diaz Melo\Desktop\tasaciones-nlc-APP"
   python app.py
   ```

2. **Android (Campo):**
   - Conectado a WiFi de la oficina
   - Abre Chrome
   - Va a: `http://192.168.1.50:5000`
   - ¡App cargada y lista para usar!

3. **Datos en tiempo real:**
   - Agrega un caso en Android
   - Al hacer blur/cambiar campo → se guarda en Windows automáticamente
   - Otro usuario en Windows lo ve inmediatamente

---

## 🔐 Seguridad en Red Local

- ✅ Seguro: Todos en mismo WiFi (red privada)
- ⚠️ Cuidado: Si alguien en el WiFi conoce tu IP, puede acceder
- ❌ Evita: Exponer a internet sin protección (usa ngrok si necesitas)

---

## 📞 Resumen Rápido

| Caso | URL |
|---|---|
| Windows (servidor) | `http://localhost:5000` |
| Mismo WiFi | `http://192.168.X.X:5000` |
| Internet remoto | ngrok → `https://abc123.ngrok.io` |

**Reemplaza `192.168.X.X` con tu IP actual.**


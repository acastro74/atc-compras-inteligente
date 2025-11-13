# 🚀 Guía de Deployment a Streamlit Cloud

## 📋 Tabla de Contenidos
1. [Preparación](#preparación)
2. [Crear Repositorio en GitHub](#crear-repositorio-en-github)
3. [Subir Código a GitHub](#subir-código-a-github)
4. [Conectar con Streamlit Cloud](#conectar-con-streamlit-cloud)
5. [Compartir con el Cliente](#compartir-con-el-cliente)

---

## 1️⃣ Preparación

### ✅ Lo que necesitas:
- [ ] Cuenta de GitHub (gratis) - [Crear aquí](https://github.com/signup)
- [ ] Cuenta de Streamlit Cloud (gratis) - [Crear aquí](https://streamlit.io/cloud)
- [ ] Los archivos del proyecto (ya los tienes)

### 📁 Archivos necesarios:
Todos estos archivos ya están listos en la carpeta `streamlit-deploy`:
- ✅ `app.py` - Aplicación principal
- ✅ `compras_engine.py` - Motor de cálculo
- ✅ `requirements.txt` - Dependencias
- ✅ `datos_demo.xlsx` - Datos de ejemplo
- ✅ `.streamlit/config.toml` - Configuración
- ✅ `README.md` - Documentación
- ✅ `.gitignore` - Archivos a ignorar

---

## 2️⃣ Crear Repositorio en GitHub

### Opción A: Usando la Interfaz Web (MÁS FÁCIL) ⭐

1. **Ve a GitHub**: https://github.com
2. **Inicia sesión** o crea tu cuenta
3. **Haz clic en el botón "+"** en la esquina superior derecha
4. **Selecciona "New repository"**
5. **Configura el repositorio**:
   - **Repository name**: `atc-compras-inteligente`
   - **Description**: `Dashboard de Compras Inteligente para ATC Tecnoval`
   - **Public** (debe ser público para Streamlit Cloud gratis)
   - ✅ Marca "Add a README file"
   - **NO** marques ".gitignore" ni "license" (ya los tenemos)
6. **Haz clic en "Create repository"**

### Opción B: Usando Git desde Terminal

Si prefieres usar comandos (más técnico):

```bash
# Ir a la carpeta del proyecto
cd ~/Desktop/streamlit-deploy

# Inicializar repositorio
git init

# Agregar archivos
git add .

# Primer commit
git commit -m "Initial commit: Asistente de Compras ATC"

# Crear repositorio en GitHub y conectar
# (Primero crea el repo vacío en GitHub)
git remote add origin https://github.com/TU-USUARIO/atc-compras-inteligente.git
git branch -M main
git push -u origin main
```

---

## 3️⃣ Subir Código a GitHub

### Usando la Interfaz Web (MÁS FÁCIL PARA NO-TÉCNICOS) ⭐

1. **Ve a tu nuevo repositorio** en GitHub
2. **Haz clic en "uploading an existing file"** (está en azul)
3. **Arrastra TODOS los archivos** de la carpeta `streamlit-deploy`:
   - app.py
   - compras_engine.py
   - requirements.txt
   - datos_demo.xlsx
   - README.md
   - .gitignore
   - Carpeta .streamlit (con config.toml dentro)

4. **Escribe un mensaje de commit**: "Subir aplicación de compras"
5. **Haz clic en "Commit changes"**

### Verificación
Tu repositorio debe verse así:
```
atc-compras-inteligente/
├── .streamlit/
│   └── config.toml
├── app.py
├── compras_engine.py
├── datos_demo.xlsx
├── requirements.txt
├── README.md
└── .gitignore
```

---

## 4️⃣ Conectar con Streamlit Cloud

### Paso a Paso:

1. **Ve a Streamlit Cloud**: https://share.streamlit.io/
2. **Haz clic en "Sign up"** o "Sign in"
3. **Conecta con tu cuenta de GitHub** (te pedirá autorización)
4. **Haz clic en "New app"** (botón arriba a la derecha)
5. **Configura tu app**:
   
   ```
   Repository: tu-usuario/atc-compras-inteligente
   Branch: main
   Main file path: app.py
   ```
   
   Ejemplo:
   ```
   Repository: arturo-cr/atc-compras-inteligente
   Branch: main
   Main file path: app.py
   ```

6. **Haz clic en "Deploy!"**

### ⏱️ Proceso de Deployment

- Verás una pantalla que dice "Your app is in the oven! 🍳"
- El deployment toma **2-5 minutos**
- Verás logs en tiempo real
- Cuando termine, aparecerá tu dashboard

### 🎉 ¡Tu App Está Viva!

Tu URL será algo como:
```
https://atc-compras-inteligente.streamlit.app
```

O también puede ser:
```
https://tu-usuario-atc-compras-inteligente-app-xyz.streamlit.app
```

---

## 5️⃣ Compartir con el Cliente

### 📧 Email Template

```
Asunto: Dashboard de Compras Inteligente - Listo para usar

Hola [Nombre del Cliente],

El Dashboard de Compras Inteligente ya está disponible en línea. 
Puedes acceder en cualquier momento sin necesidad de instalar nada:

🔗 Link del Dashboard: https://tu-app.streamlit.app

¿Cómo usarlo?
1. Haz clic en el link
2. En el panel lateral, haz clic en "Browse files"
3. Carga tu archivo Excel con los datos de inventario
4. ¡Listo! El sistema analizará automáticamente

El dashboard incluye:
• 📊 Resumen Ejecutivo con KPIs principales
• 🛒 Workbench con tabla detallada y filtros
• 📥 Exportación de resultados a Excel/CSV

Nota: Si quieres probar con datos de ejemplo, incluimos un archivo 
de demo que se carga automáticamente al abrir el dashboard.

Cualquier duda, quedo atento.

Saludos,
[Tu nombre]
```

### 🎯 Instrucciones para el Cliente (1 página)

También puedes darles esta guía simple:

```
═══════════════════════════════════════════════════════════
  DASHBOARD DE COMPRAS INTELIGENTE - GUÍA DE USO
═══════════════════════════════════════════════════════════

🔗 Link: https://tu-app.streamlit.app

📋 PASOS PARA USAR:

1. Abre el link en tu navegador (Chrome, Safari, Firefox)

2. En el panel izquierdo verás "📁 Fuente de Datos"

3. Haz clic en "Browse files" y selecciona tu archivo Excel

4. El archivo debe tener 5 hojas:
   • INVENTARIO
   • COMPRAS
   • VENTAS
   • COSTOS (inventado)
   • PRESUPUESTO (inventado)

5. El sistema procesará automáticamente (toma 10-30 segundos)

6. Explora las 2 pantallas:
   📊 Resumen Ejecutivo - KPIs generales
   🛒 Workbench de Compras - Tabla detallada con filtros

7. Usa los filtros en el panel lateral para:
   • Filtrar por estado (Crítico, Riesgo, Normal)
   • Filtrar por marca
   • Buscar artículos específicos

8. Exporta resultados:
   • 📥 Botón "Exportar a CSV" o "Exportar a Excel"
   • Se descargará un archivo con las sugerencias

═══════════════════════════════════════════════════════════
¿NECESITAS AYUDA?
Contacta a: [tu email]
═══════════════════════════════════════════════════════════
```

---

## 🔧 Configuración Avanzada (Opcional)

### Personalizar URL

1. Ve a tu app en Streamlit Cloud
2. Haz clic en "Settings"
3. En "App URL", puedes cambiar el nombre
4. Ejemplo: `atc-tecnoval-compras.streamlit.app`

### Agregar Password Protection

Si quieres que el dashboard requiera contraseña:

1. Ve a tu app en Streamlit Cloud
2. Haz clic en "Settings" → "Secrets"
3. Agrega:
   ```toml
   password = "tu_password_secreto"
   ```
4. Modifica `app.py` para agregar autenticación

### Variables de Entorno / Secretos

Si necesitas conexión a base de datos:

1. En Streamlit Cloud → Settings → Secrets
2. Agrega variables como:
   ```toml
   [database]
   host = "tu-servidor.com"
   user = "usuario"
   password = "contraseña"
   ```

---

## 📊 Monitoreo y Actualizaciones

### Ver Analytics

1. En tu app de Streamlit Cloud
2. Haz clic en "Analytics"
3. Verás:
   - Número de visitas
   - Tiempo de uso
   - Errores

### Actualizar la App

**Opción 1: Desde GitHub Web**
1. Ve a tu repositorio
2. Haz clic en el archivo que quieres editar
3. Haz clic en el ícono de lápiz (Edit)
4. Haz los cambios
5. Haz clic en "Commit changes"
6. Streamlit Cloud actualizará automáticamente (1-2 min)

**Opción 2: Desde Terminal (Git)**
```bash
# Hacer cambios en tus archivos locales
# Luego:
git add .
git commit -m "Descripción de cambios"
git push
```

### Reiniciar App

Si la app se queda colgada:
1. En Streamlit Cloud → Tu app
2. Haz clic en los 3 puntos (⋮)
3. "Reboot app"

---

## 🆘 Solución de Problemas

### Error: "Requirements not found"
- Verifica que `requirements.txt` esté en la raíz del repo
- Verifica que los nombres de paquetes sean correctos

### Error: "Module not found"
- Agrega el módulo faltante a `requirements.txt`
- Haz commit y push

### Error: "App not loading"
- Revisa los logs en Streamlit Cloud
- Verifica que `app.py` esté en la raíz
- Verifica que no haya errores de sintaxis

### La app es muy lenta
- Verifica que el archivo Excel no sea muy grande (< 50 MB)
- Usa `@st.cache_data` para cachear funciones pesadas
- Streamlit Cloud gratis tiene recursos limitados

### El archivo de demo no carga
- Verifica que `datos_demo.xlsx` esté en el repositorio
- Verifica que el nombre sea exacto (case-sensitive)

---

## ✅ Checklist Final

Antes de compartir con el cliente:

- [ ] App desplegada y funcionando
- [ ] URL personalizada (opcional)
- [ ] Probado con archivo de ejemplo
- [ ] Probado con archivo real del cliente
- [ ] Filtros funcionando correctamente
- [ ] Exportación funcionando
- [ ] README actualizado con la URL real
- [ ] Instrucciones enviadas al cliente

---

## 🎉 ¡Listo!

Tu dashboard está en línea y listo para usar. El cliente puede:
- ✅ Acceder desde cualquier dispositivo
- ✅ Cargar sus archivos Excel
- ✅ Ver análisis en tiempo real
- ✅ Exportar resultados
- ✅ Sin instalar nada

**URL de tu app**: https://tu-app.streamlit.app

---

## 📞 Recursos Adicionales

- [Documentación Streamlit Cloud](https://docs.streamlit.io/streamlit-community-cloud)
- [Foro de Streamlit](https://discuss.streamlit.io/)
- [GitHub Guides](https://guides.github.com/)

---

**Tiempo total estimado**: 15-20 minutos  
**Costo**: $0 (100% gratis)  
**Mantenimiento**: Automático

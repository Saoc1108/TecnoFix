# 🔧 TECNOFIX - Sistema de Gestión para Servicio Técnico

![Django](https://img.shields.io/badge/Django-5.0-092E20?style=for-the-badge&logo=django)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python)
![Status](https://img.shields.io/badge/Estado-Finalizado-success?style=for-the-badge)

**TecnoFix** es una solución web integral diseñada para optimizar el flujo operativo de servicios técnicos. El sistema permite la trazabilidad completa de Órdenes de Servicio (OS), gestión de inventario, control de mermas y asignación de tareas a técnicos, resolviendo la problemática de la desorganización y la pérdida de información en talleres de reparación.

Este proyecto fue desarrollado como trabajo de titulación para la carrera de **Ingeniería de Ejecución en Informática**, aplicando metodología **Scrum** y arquitectura **MVT**.

---

## 🚀 Características Principales

### 🛠️ Gestión de Servicios (Service Orders)
* **Ciclo de vida completo:** Creación, diagnóstico, reparación y entrega de equipos.
* **Historial de Estados Automatizado:** Registro inmutable de cambios de estado (`OSStatusHistory`) para auditoría.
* **Generación de Folios:** Identificadores únicos para seguimiento de clientes.

### 👥 Gestión de Recursos Humanos
* **Roles y Permisos (RBAC):** Sistema robusto donde los Administradores gestionan todo, y los Técnicos tienen vistas restringidas mediante `TechnicianReadonlyMixin`.
* **Asignación de Tareas:** Distribución de órdenes de servicio a técnicos específicos con métricas de tiempos de resolución.

### 📦 Inventario y Control de Mermas
* **Stock en Tiempo Real:** Control de repuestos e insumos.
* **Gestión de Mermas:** Módulo específico para registrar pérdidas y auditar materiales defectuosos o dañados durante el proceso.

### 📊 Reportes y Business Intelligence
* **Rendimiento Técnico:** Informes sobre productividad por técnico.
* **Análisis de Mermas:** Reportes detallados para reducción de costos operativos.

---

## 🏗️ Arquitectura y Tecnologías

El sistema sigue una arquitectura monolítica basada en el patrón **Modelo-Vista-Template (MVT)** de Django, priorizando la seguridad y la integridad de datos.

* **Backend:** Python 3.12, Django Framework.
* **Base de Datos:** SQLite (Entorno de desarrollo), compatible con PostgreSQL.
* **Frontend:** Django Templates, HTML5, CSS3 (Bootstrap), JavaScript.
* **Seguridad:** Autenticación nativa de Django, Hash de contraseñas (PBKDF2), protección CSRF.
* **Herramientas:** Git, Virtualenv.

---

## ⚙️ Instalación y Despliegue Local

Sigue estos pasos para ejecutar el proyecto en tu máquina local:

### 1. Prerrequisitos
* Python 3.10 o superior.
* Git.

### 2. Clonar el Repositorio
git clone [https://github.com/TU_USUARIO/tecnofix.git](https://github.com/TU_USUARIO/tecnofix.git)
cd tecnofix

### 3. Configurar el Entorno Virtual
Es recomendable aislar las dependencias del proyecto:

Windows:

python -m venv venv
.\venv\Scripts\activate

macOS/Linux:

python3 -m venv venv
source venv/bin/activate

### 4. Instalar Dependencias

pip install -r requirements.txt

### 5. Configurar la Base de Datos
Aplica las migraciones para generar el esquema relacional:

python manage.py migrate

### 6. Crear un Superusuario (Administrador)
Para acceder al panel de control total:

python manage.py createsuperuser
# Sigue las instrucciones en pantalla

### 7. Iniciar el Servidor

python manage.py runserver
Accede al sistema en: http://127.0.0.1:8000/

Accede al panel admin en: http://127.0.0.1:8000/admin/

🧪 Rutas Clave para Pruebas
Si eres reclutador o revisor, te sugiero explorar las siguientes rutas en el panel de administración (/admin):

/admin/services/serviceorder/: Núcleo del negocio. Prueba crear una orden y cambiar su estado para ver cómo se genera el historial automático abajo (Inline).

/admin/services/osassignment/: Asigna la orden creada a un usuario técnico.

/admin/inventory/stockmovement/: Registra entradas o salidas de repuestos.

Metodología de Desarrollo
El proyecto fue gestionado utilizando Scrum, con una planificación dividida en 5 Sprints de 2 semanas cada uno, abarcando desde el levantamiento de requerimientos hasta las pruebas de calidad (QA) y despliegue.

✒️ Autor
Sebastián Alejandro Olmos Cordero Ingeniero de Ejecución en Informática - Mención Desarrollo de Sistemas
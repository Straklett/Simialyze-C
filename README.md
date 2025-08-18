INSTRUCCIONES PARA LA INSTALACIÓN Y EJECUCIÓN (Mísmo contenido que Instrucciones.txt)
Debido a la complejidad de las dependencias me ha sido imposible empaquetar la aplicación como un ejecutable, por eso he tenido que distribuirla como instrucciones y scripts de Python.
Si eres nuevo/a usando Python, sigue cuidadosamente las siguientes instrucciones para no crear un caos en tu PC.

Primero necesitas descargar Python desde su web oficial, idealmente busca la versión 3.10.8 que es con la que se hicieron todas las pruebas.
También descarga VS Code desde su web oficial. Este es el entorno recomendado. 
Si eres un usuario avanzado y quieres usar otro entorno, pues qué bien, supongo que se puede. No soy un usuario avanzado.

Ahora sí, sigue los siguientes pasos:
1. Necesitas tener instalado Python en tu equipo, la versión recomendada es la 3.10.8
2. Asegúrate de haber descargado los archivos "install.py", "download_models.py", "requirements.txt" y "simialyze-c-v9.py", y que todos estén en la misma carpeta. Se recomienda crear una carpeta nueva para mantener el orden.
3. Abre la carpeta en tu entorno de desarrollo (VS Code recomendado), asegúrate de tener seleccionado Python como interprete (Oprime F1, luego "Select Interpreter" y selecciona la versión de Python recomendada. (Es posible que versiones más actuales tengan problemas de compatibilidad)
4. Abre una terminal (Ctrl + ñ, o bien en los puntos al final del menú superior) y ejectua la instrucción: 
py install.py
5. Se ejecutarán una serie de instrucciones que, en orden, crearan un entorno virtual llamado "venv", instalarán las dependencias necesarias en dicho entorno, y se descargarán los modelos necesarios en una carpeta llamada "models".
Una vez finalizada la instalación, activa el entorno virtual escribiendo la instrucción: 
.\venv\scripts\activate
(Para los siguientes usos del programa, solo necesitarás abrir la carpeta en el entorno de desarrollo y ejecutar este último comando al iniciar)
6. Escribe la instrucción: 
py simialyze-c-v9.py 
Con esto el programa debería ejecutarse y estar listo para trabajar.

NOTA IMPORTANTE: Para que el el software identifique la columna con los ítems, ésta debe titularse "Item" como en el ejemplo. No importa su ubicación, pero debe tener ese nombre como título.

Te recomendamos crear una carpeta donde colocar tus bases de datos (siempre en .xlsx) y como directorio de exportación, pues cada análisis generará un archivo nuevo y, aunque contiene marcas para identificarlo, es más fácil trabajar cuando todo está or

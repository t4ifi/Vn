# Vn.py

> **Autoría y descargo de responsabilidad**
>
> Herramienta creada por **Andrés Núñez**. Se proporciona únicamente con fines
> educativos y para evaluaciones de seguridad autorizadas. El autor no se hace
> responsable del uso que terceros hagan de esta herramienta ni de los daños o
> consecuencias derivados de dicho uso. Quien la utilice es responsable de cumplir
> las leyes aplicables y de contar con autorización expresa para evaluar cualquier
> sistema.

Generador de consultas Google Dork para reconocimiento autorizado.

## Requisitos

- Python 3.10 o superior
- Sin dependencias externas

## Uso

Modo interactivo:

```powershell
python .\vn.py
```

Generar una categoría:

```powershell
python .\vn.py example.com --category 1
```

Generar las 58 consultas:

```powershell
python .\vn.py example.com --all
```

Listar categorías:

```powershell
python .\vn.py --list
```

Salida JSON:

```powershell
python .\vn.py example.com --all --json
```

## Uso responsable

Usa Vn.py únicamente sobre dominios que controles o para los que tengas autorización
expresa. El programa genera consultas; no automatiza búsquedas ni accede a los resultados.

## Pruebas

```powershell
python -m unittest discover -s tests -v
```

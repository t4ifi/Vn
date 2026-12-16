#!/usr/bin/env python3
"""Generate Google Dork queries for authorized security assessments."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from urllib.parse import quote_plus, urlsplit


@dataclass(frozen=True)
class Category:
    id: int
    name: str
    description: str
    template: str


CATEGORIES = (
    Category(1, "Archivos .env", "Variables de entorno expuestas", 'filetype:env OR inurl:"/.env"'),
    Category(2, "Configuración PHP", "Archivos de configuración PHP", 'filetype:php inurl:"config"'),
    Category(3, "Configuración WordPress", "Credenciales de WordPress", 'inurl:"wp-config.php"'),
    Category(4, "Repositorio Git", "Metadatos Git accesibles", 'inurl:"/.git/"'),
    Category(5, "Repositorio SVN", "Metadatos SVN accesibles", 'inurl:"/.svn/"'),
    Category(6, "Repositorio Mercurial", "Metadatos Mercurial accesibles", 'inurl:"/.hg/"'),
    Category(7, "Archivos de respaldo", "Copias de seguridad comunes", 'filetype:bak OR filetype:backup OR filetype:bkp'),
    Category(8, "Archivos antiguos", "Archivos con extensiones antiguas", 'filetype:old OR filetype:orig OR filetype:save'),
    Category(9, "Volcados SQL", "Exportaciones de bases de datos", 'filetype:sql "INSERT INTO"'),
    Category(10, "Bases de datos", "Archivos de base de datos accesibles", 'filetype:db OR filetype:sqlite OR filetype:mdb'),
    Category(11, "Archivos de log", "Registros con información sensible", 'filetype:log'),
    Category(12, "Claves API", "Posibles claves API en texto", '"api_key" OR "api-key" OR "apikey"'),
    Category(13, "Secretos", "Tokens y secretos en archivos", '"client_secret" OR "secret_key" OR "access_token"'),
    Category(14, "Contraseñas", "Referencias a contraseñas", '"password" OR "passwd"'),
    Category(15, "PHPInfo", "Información de configuración PHP", 'inurl:"phpinfo.php"'),
    Category(16, "Listado de directorios", "Directorios con índice habilitado", 'intitle:"Index of /"'),
    Category(17, "Directorios sensibles", "Rutas de administración o datos", 'inurl:"/admin/" OR inurl:"/data/"'),
    Category(18, "Directorios de carga", "Rutas para archivos subidos", 'inurl:"/uploads/" OR inurl:"/upload/"'),
    Category(19, "Paneles administrativos", "Interfaces administrativas", 'inurl:"admin" intitle:"admin"'),
    Category(20, "Páginas de login", "Interfaces de autenticación", 'inurl:"login" intitle:"login"'),
    Category(21, "cPanel", "Panel de control cPanel", 'inurl:"/cpanel"'),
    Category(22, "Webmail", "Interfaces de correo web", 'inurl:"webmail"'),
    Category(23, "WordPress admin", "Acceso administrativo de WordPress", 'inurl:"wp-admin"'),
    Category(24, "Plugins WordPress", "Plugins instalados", 'inurl:"/wp-content/plugins/"'),
    Category(25, "Temas WordPress", "Temas instalados", 'inurl:"/wp-content/themes/"'),
    Category(26, "Joomla", "Instalaciones Joomla", 'inurl:"/administrator/" OR inurl:"/components/"'),
    Category(27, "Drupal", "Instalaciones Drupal", 'inurl:"/sites/default/" OR inurl:"/user/login"'),
    Category(28, "Magento", "Instalaciones Magento", 'inurl:"/admin" OR inurl:"/app/etc/"'),
    Category(29, "phpMyAdmin", "Interfaces phpMyAdmin", 'inurl:"phpmyadmin"'),
    Category(30, "Estado del servidor", "Páginas de estado", 'intitle:"Server Status" OR inurl:"server-status"'),
    Category(31, "Configuración Apache", "Configuración de Apache", 'filetype:conf inurl:"apache"'),
    Category(32, "Configuración Nginx", "Configuración de Nginx", 'filetype:conf inurl:"nginx"'),
    Category(33, "Configuración Docker", "Archivos Docker accesibles", 'inurl:"docker-compose" OR filetype:yml "services:"'),
    Category(34, "Configuración Kubernetes", "Manifiestos Kubernetes", 'filetype:yml "apiVersion:" "kind:"'),
    Category(35, "Almacenamiento cloud", "Buckets o contenedores públicos", '"storage.googleapis.com" OR "blob.core.windows.net"'),
    Category(36, "Amazon S3", "Buckets Amazon S3", '"s3.amazonaws.com"'),
    Category(37, "Azure Blob", "Contenedores Azure Blob", '"blob.core.windows.net"'),
    Category(38, "Google Storage", "Buckets Google Cloud Storage", '"storage.googleapis.com"'),
    Category(39, "Mensajes de error", "Errores visibles al usuario", '"Warning:" OR "Fatal error:"'),
    Category(40, "Stack traces", "Trazas de excepción", '"Stack trace:" OR "Traceback (most recent call last)"'),
    Category(41, "Modo debug", "Páginas con depuración activa", '"DEBUG" OR "debug mode"'),
    Category(42, "Archivos de prueba", "Archivos de prueba expuestos", 'inurl:"test" OR inurl:"sample"'),
    Category(43, "Entornos staging", "Entornos de preproducción", 'inurl:"staging" OR inurl:"stage"'),
    Category(44, "Entornos desarrollo", "Entornos de desarrollo", 'inurl:"dev" OR inurl:"development"'),
    Category(45, "Subdominios", "Subdominios y servicios", 'inurl:"*"'),
    Category(46, "Hosts internos", "Referencias a nombres internos", '"internal" OR "intranet"'),
    Category(47, "XML-RPC", "Endpoints XML-RPC", 'inurl:"xmlrpc.php"'),
    Category(48, "GraphQL", "Endpoints GraphQL", 'inurl:"graphql"'),
    Category(49, "Swagger", "Documentación Swagger", 'inurl:"swagger" OR inurl:"api-docs"'),
    Category(50, "Documentación API", "Documentación de APIs", 'inurl:"/api/" intitle:"API"'),
    Category(51, "robots.txt", "Reglas de robots", 'inurl:"robots.txt"'),
    Category(52, "Sitemap", "Mapas del sitio", 'inurl:"sitemap.xml"'),
    Category(53, "Cross-domain", "Políticas cross-domain", 'inurl:"crossdomain.xml"'),
    Category(54, "security.txt", "Archivo security.txt", 'inurl:"security.txt"'),
    Category(55, "Correos expuestos", "Direcciones de correo visibles", '"@*"'),
    Category(56, "Servicios FTP", "Referencias a FTP", 'inurl:"ftp"'),
    Category(57, "Servicios SSH", "Referencias a SSH", 'inurl:"ssh"'),
    Category(58, "Vectores RCE", "Puntos de ejecución de comandos", 'inurl:"cmd" OR inurl:"exec" OR inurl:"command"'),
)


DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$",
    re.IGNORECASE,
)


def normalize_domain(value: str) -> str:
    """Normalize a domain or URL and reject invalid hostnames."""
    raw = value.strip()
    if not raw:
        raise ValueError("El dominio no puede estar vacío.")

    candidate = raw if "://" in raw else f"//{raw}"
    parsed = urlsplit(candidate)
    host = parsed.hostname or ""
    host = host.lower().rstrip(".")
    if host.startswith("www."):
        host = host[4:]

    if not DOMAIN_RE.fullmatch(host):
        raise ValueError(
            "Dominio inválido. Usa un dominio como example.com o una URL completa."
        )
    return host


def build_dork(domain: str, category: Category) -> str:
    """Build a copy-paste-ready Google Dork."""
    return f"site:{domain} {category.template}"


def build_search_url(dork: str) -> str:
    """Build a Google search URL for a generated dork."""
    return f"https://www.google.com/search?q={quote_plus(dork)}"


def print_categories() -> None:
    for category in CATEGORIES:
        print(f"{category.id:02d}. {category.name} — {category.description}")


def interactive_mode() -> int:
    print("\nVn.py — Google Dork Generator")
    print("Usa esta herramienta únicamente en sistemas autorizados.\n")

    while True:
        try:
            domain = normalize_domain(input("Dominio objetivo (ej. example.com): "))
            break
        except ValueError as error:
            print(f"Error: {error}")

    print("\nCategorías disponibles:")
    print_categories()
    print("A. Todas las categorías")
    print("0. Salir")

    while True:
        choice = input("\nSelecciona una categoría: ").strip().lower()
        if choice == "0":
            return 0
        if choice == "a":
            selected = CATEGORIES
            break
        if choice.isdigit() and 1 <= int(choice) <= len(CATEGORIES):
            selected = (CATEGORIES[int(choice) - 1],)
            break
        print("Selección inválida.")

    print(f"\nConsultas para {domain}:")
    for category in selected:
        print(f"\n[{category.id:02d}] {category.name}")
        print(build_dork(domain, category))
    return 0


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Genera consultas Google Dork para pruebas autorizadas."
    )
    parser.add_argument("domain", nargs="?", help="Dominio objetivo, por ejemplo example.com")
    parser.add_argument("-c", "--category", type=int, help="Número de categoría (1-58)")
    parser.add_argument("-a", "--all", action="store_true", help="Generar las 58 consultas")
    parser.add_argument("-l", "--list", action="store_true", help="Listar categorías")
    parser.add_argument("--json", action="store_true", help="Emitir JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = create_parser().parse_args(argv)

    if args.list:
        if args.json:
            print(json.dumps([
                {
                    "id": category.id,
                    "name": category.name,
                    "description": category.description,
                }
                for category in CATEGORIES
            ], ensure_ascii=False, indent=2))
        else:
            print_categories()
        return 0

    if args.domain is None:
        return interactive_mode()

    try:
        domain = normalize_domain(args.domain)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2

    if args.category is not None and args.all:
        print("Error: usa --category o --all, no ambos.", file=sys.stderr)
        return 2
    if args.category is None and not args.all:
        print("Error: indica --category N o --all.", file=sys.stderr)
        return 2
    if args.category is not None and not 1 <= args.category <= len(CATEGORIES):
        print("Error: la categoría debe estar entre 1 y 58.", file=sys.stderr)
        return 2

    selected = CATEGORIES if args.all else (CATEGORIES[args.category - 1],)
    results = [
        {
            "id": category.id,
            "name": category.name,
            "dork": build_dork(domain, category),
            "url": build_search_url(build_dork(domain, category)),
        }
        for category in selected
    ]

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for result in results:
            print(f"[{result['id']:02d}] {result['name']}")
            print(result["dork"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

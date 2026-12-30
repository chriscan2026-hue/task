#!/usr/bin/env python3
"""Task Tracker CLI: gestiona tareas guardadas en tasks.json."""
import json
import sys
from datetime import datetime
from pathlib import Path

ARCHIVO = Path("tasks.json")  # se crea en la carpeta actual
ESTADOS = ("todo", "in-progress", "done")

AYUDA = """Uso:
  python task_cli.py add "descripcion"
  python task_cli.py update ID "nueva descripcion"
  python task_cli.py delete ID
  python task_cli.py mark-in-progress ID
  python task_cli.py mark-done ID
  python task_cli.py list [todo|in-progress|done]"""


def cargar():
    if not ARCHIVO.exists():
        return []
    try:
        tareas = json.loads(ARCHIVO.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        sys.exit(f"Error: {ARCHIVO} no es un JSON valido.")
    if not isinstance(tareas, list):
        sys.exit(f"Error: {ARCHIVO} debe contener una lista.")
    return tareas


def guardar(tareas):
    ARCHIVO.write_text(json.dumps(tareas, indent=2, ensure_ascii=False), encoding="utf-8")


def ahora():
    return datetime.now().isoformat(timespec="seconds")


def buscar(tareas, texto_id):
    for tarea in tareas:
        if str(tarea["id"]) == texto_id:
            return tarea
    sys.exit(f"Error: no existe la tarea con ID {texto_id}.")


def validar(texto):
    texto = texto.strip()
    if not texto:
        sys.exit("Error: la descripcion no puede estar vacia.")
    return texto


def agregar(descripcion):
    tareas = cargar()
    nuevo_id = max((t["id"] for t in tareas), default=0) + 1
    fecha = ahora()
    tareas.append({
        "id": nuevo_id,
        "description": validar(descripcion),
        "status": "todo",
        "createdAt": fecha,
        "updatedAt": fecha,
    })
    guardar(tareas)
    print(f"Tarea agregada (ID: {nuevo_id})")


def modificar(texto_id, campo, valor):
    tareas = cargar()
    tarea = buscar(tareas, texto_id)
    tarea[campo] = valor
    tarea["updatedAt"] = ahora()
    guardar(tareas)
    print(f"Tarea {texto_id} actualizada")


def eliminar(texto_id):
    tareas = cargar()
    tareas.remove(buscar(tareas, texto_id))
    guardar(tareas)
    print(f"Tarea {texto_id} eliminada")


def listar(estado=None):
    if estado and estado not in ESTADOS:
        sys.exit(f"Error: estado invalido. Usa: {', '.join(ESTADOS)}")
    tareas = [t for t in cargar() if not estado or t["status"] == estado]
    if not tareas:
        print("No hay tareas.")
    for t in tareas:
        print(f"[{t['id']}] ({t['status']}) {t['description']}")
        print(f"      creada: {t['createdAt']}  actualizada: {t['updatedAt']}")


def main(args):
    match args:
        case ["add", descripcion]:
            agregar(descripcion)
        case ["update", texto_id, descripcion]:
            modificar(texto_id, "description", validar(descripcion))
        case ["delete", texto_id]:
            eliminar(texto_id)
        case ["mark-in-progress", texto_id]:
            modificar(texto_id, "status", "in-progress")
        case ["mark-done", texto_id]:
            modificar(texto_id, "status", "done")
        case ["list"]:
            listar()
        case ["list", estado]:
            listar(estado)
        case _:
            sys.exit(AYUDA)


if __name__ == "__main__":
    main(sys.argv[1:])

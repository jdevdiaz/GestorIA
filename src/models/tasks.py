"""
Cliente para Google Tasks API y notificaciones por Telegram.
"""
from datetime import datetime, timedelta, timezone
from typing import Any

import requests
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config.settings import GOOGLE_CREDENTIALS, GOOGLE_TASKS_TASKLIST_ID

SCOPES = ["https://www.googleapis.com/auth/tasks"]


def _get_tasks_service():
    """Construye el cliente autenticado de Google Tasks."""
    creds = Credentials.from_service_account_file(GOOGLE_CREDENTIALS, scopes=SCOPES)
    return build("tasks", "v1", credentials=creds, cache_discovery=False)


def crear_tarea(
    titulo: str, fecha_limite: str | None, notas: str = "", tasklist_id: str | None = None
) -> str | None:
    """Crea una tarea en Google Tasks y retorna el task_id."""
    try:
        service = _get_tasks_service()
        lista = tasklist_id or GOOGLE_TASKS_TASKLIST_ID or "@default"

        body: dict[str, Any] = {"title": titulo, "notes": notas or ""}
        if fecha_limite:
            due_dt = datetime.strptime(fecha_limite, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            body["due"] = due_dt.isoformat().replace("+00:00", "Z")

        result = service.tasks().insert(tasklist=lista, body=body).execute()
        return result.get("id")
    except (ValueError, HttpError, OSError) as exc:
        print(f"[GoogleTasks] Error creando tarea: {exc}")
        return None
    except Exception as exc:
        print(f"[GoogleTasks] Error inesperado creando tarea: {exc}")
        return None


def listar_tareas_proximas(horas: int = 24, tasklist_id: str | None = None) -> list[dict]:
    """Lista tareas pendientes que vencen en las próximas N horas."""
    try:
        service = _get_tasks_service()
        lista = tasklist_id or GOOGLE_TASKS_TASKLIST_ID or "@default"
        now = datetime.now(timezone.utc)
        limite = now + timedelta(hours=horas)

        result = (
            service.tasks()
            .list(tasklist=lista, showCompleted=False, showHidden=False, maxResults=100)
            .execute()
        )
        items = result.get("items", [])
        proximas = []

        for task in items:
            due = task.get("due")
            if not due:
                continue
            due_dt = datetime.fromisoformat(due.replace("Z", "+00:00"))
            if now <= due_dt <= limite:
                proximas.append(task)
        return proximas
    except HttpError as exc:
        print(f"[GoogleTasks] Error listando tareas próximas: {exc}")
        return []
    except Exception as exc:
        print(f"[GoogleTasks] Error inesperado listando tareas: {exc}")
        return []


def marcar_completada(task_id: str, tasklist_id: str | None = None) -> bool:
    """Marca una tarea como completada."""
    try:
        service = _get_tasks_service()
        lista = tasklist_id or GOOGLE_TASKS_TASKLIST_ID or "@default"
        completed_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

        service.tasks().patch(
            tasklist=lista,
            task=task_id,
            body={"status": "completed", "completed": completed_at},
        ).execute()
        return True
    except HttpError as exc:
        print(f"[GoogleTasks] Error marcando completada: {exc}")
        return False
    except Exception as exc:
        print(f"[GoogleTasks] Error inesperado marcando completada: {exc}")
        return False


def verificar_y_notificar(bot_token: str, chat_id: str, tasklist_id: str | None = None) -> dict:
    """
    Revisa tareas que vencen en las próximas 2 horas y notifica por Telegram.
    """
    try:
        tareas_proximas = listar_tareas_proximas(horas=2, tasklist_id=tasklist_id)
        if not tareas_proximas:
            return {"ok": True, "notified": 0, "message": "Sin alertas pendientes"}

        lineas = ["⏰ Tareas próximas a vencer (<= 2h):"]
        for t in tareas_proximas:
            due = t.get("due", "")
            due_fmt = due.replace("T", " ").replace("Z", " UTC") if due else "sin fecha"
            lineas.append(f"- {t.get('title', 'Sin título')} | vence: {due_fmt}")

        text = "\n".join(lineas)
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        resp = requests.post(
            url,
            json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"},
            timeout=10,
        )
        resp.raise_for_status()
        payload = resp.json()
        if not payload.get("ok"):
            return {"ok": False, "notified": 0, "message": payload}

        return {"ok": True, "notified": len(tareas_proximas), "message": "Alerta enviada"}
    except requests.RequestException as exc:
        return {"ok": False, "notified": 0, "message": f"Error Telegram: {exc}"}
    except Exception as exc:
        return {"ok": False, "notified": 0, "message": f"Error inesperado: {exc}"}

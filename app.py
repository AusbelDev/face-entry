import flet as ft
import cv2
import numpy as np
from threading import Event
from services.config import CAMERA_INDEX, DOOR_OPEN_SECS
from services.access_control import open_door, buzz_error
from face_recog.camera import CameraWorker
from database.db import SessionLocal
from database.models import Member
from face_recog.enroll import create_member_and_enroll


class AppState:
    stop_event = Event()
    cam_worker: CameraWorker | None = None


state = AppState()


def main(page: ft.Page):
    page.title = "Face Entry System"
    page.window_width = 1100
    page.window_height = 720


    # Live tab UI
    live_image = ft.Image(width=640, height=360, fit=ft.ImageFit.CONTAIN)
    status_text = ft.Text("Camera stopped", size=14)


    def on_frame(frame_bgr):
        # Convert BGR->RGB and show
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        _, png_bytes = cv2.imencode(".png", frame_rgb)
        live_image.src_base64 = png_bytes.tobytes()
        page.update()


    def on_match(name, score):
        if name:
            status_text.value = f"Match: {name} (score={score:.3f})"
        else:
            status_text.value = f"Unknown (best score={score:.3f})"
        page.update()


    def decision_cb(decision, name, _score):
        if decision == "ALLOWED":
            open_door(DOOR_OPEN_SECS)
        else:
            buzz_error(0.4)


    def start_camera(_):
        start_btn.disabled = True
        stop_btn.disabled = False
        page.update()
        state.cam_worker = CameraWorker(
            camera_index=CAMERA_INDEX, on_frame=on_frame, on_match=on_match, decision_cb=decision_cb
        )
        state.cam_worker.start()
        status_text.value = "Camera started"
        page.update()


    def stop_camera(_):
        if state.cam_worker:
            state.cam_worker.stop()
            state.cam_worker = None
        start_btn.disabled = False
        stop_btn.disabled = True
        status_text.value = "Camera stopped"
        page.update()


    start_btn = ft.ElevatedButton("Start Camera", on_click=start_camera)
    stop_btn = ft.OutlinedButton("Stop Camera", on_click=stop_camera, disabled=True)


    live_tab = ft.Column([
        ft.Row([start_btn, stop_btn, status_text], alignment=ft.MainAxisAlignment.START),
        live_image,
    ], scroll=ft.ScrollMode.AUTO)


    # Members tab
    name_in = ft.TextField(label="Name", width=260)
    email_in = ft.TextField(label="Email", width=260)
    phone_in = ft.TextField(label="Phone", width=200)
    filepicker = ft.FilePicker()
    picked_path = {"path": None}


    def on_pick_result(e: ft.FilePickerResultEvent):
        if e.files and len(e.files) > 0:
            picked_path["path"] = e.files[0].path
            page.snack_bar = ft.SnackBar(ft.Text(f"Selected: {picked_path['path']}"))
            page.snack_bar.open = True
            page.update()


    filepicker.on_result = on_pick_result
    page.overlay.append(filepicker)


    members_table = ft.DataTable(columns=[
        ft.DataColumn(ft.Text("ID")),
        ft.DataColumn(ft.Text("Name")),
        ft.DataColumn(ft.Text("Active")),
    ], rows=[])


    def refresh_members():
        members_table.rows.clear()
        with SessionLocal() as s:
            rows = s.query(Member).all()
            for m in rows:
                def toggle_factory(mid, curr):
                    def _(_e):
                        with SessionLocal() as s2:
                            obj = s2.get(Member, mid)
                            obj.is_active = not curr
                            s2.commit()
                        refresh_members()
                    return _
                members_table.rows.append(ft.DataRow(cells=[
                    ft.DataCell(ft.Text(str(m.id))),
                    ft.DataCell(ft.Text(m.name)),
                    ft.DataCell(ft.Switch(value=m.is_active, on_change=toggle_factory(m.id, m.is_active))),
                ]))
        page.update()


    def add_member(_):
        if not picked_path["path"]:
            page.dialog = ft.AlertDialog(title=ft.Text("Please choose an image first."))
            page.dialog.open = True
            page.update()
            return
        mid = create_member_and_enroll(name_in.value, email_in.value, phone_in.value, picked_path["path"])
        name_in.value = email_in.value = phone_in.value = ""
        picked_path["path"] = None
        refresh_members()
        page.snack_bar = ft.SnackBar(ft.Text(f"Added member id {mid}"))
        page.snack_bar.open = True
        page.update()


    def choose_img(_):
        filepicker.pick_files(allow_multiple=False)


    add_controls = ft.Row([
        name_in, email_in, phone_in,
        ft.ElevatedButton("Choose Image", on_click=choose_img),
        ft.FilledButton("Add Member", on_click=add_member),
    ], alignment=ft.MainAxisAlignment.START)


    members_tab = ft.Column([add_controls, ft.Divider(), members_table])
    refresh_members()


    # Tabs
    tabs = ft.Tabs(expand=1, tabs=[
        ft.Tab(text="Live" , content=live_tab),
        ft.Tab(text="Members", content=members_tab),
    ])


    page.add(tabs)


ft.app(target=main)

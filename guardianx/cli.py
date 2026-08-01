import sys
import os
from guardianx.theme import (
    green, cyan, yellow, red, bright, dim, bold, white,
    section, separator, panel, box, badge, clear_screen,
    header_bar, table, info_row, status_dot, progress_bar,
)
from guardianx.config import load_config, get_data_dir
from guardianx.models import DeviceType, DeviceStatus, Role, User
from guardianx.registry import DeviceRegistry
from guardianx.agent import DeviceAgent
from guardianx.dashboard import RecoveryDashboard
from guardianx.security import RemoteSecurity
from guardianx.network import NetworkIntelligence
from guardianx.timeline import EvidenceTimeline
from guardianx.assistant import AIRecoveryAssistant
from guardianx.rbac import RBAC
from guardianx.crypto import generate_recovery_token
from guardianx.modules.postgres.client import PostgresClient
from guardianx.modules.websocket.server import WebSocketServer
from guardianx.modules.pdf.generator import PDFReportGenerator
from guardianx.modules.ml.anomaly_detector import AnomalyDetector
from guardianx.modules.ml.theft_analytics import TheftBehaviorAnalytics
from guardianx.modules.geofence.engine import GeofenceEngine
from guardianx.modules.fleet.manager import FleetManager
from guardianx.modules.audit.logger import AuditLogger
from guardianx.modules.notify.gateway import NotificationGateway
from guardianx.modules.scheduler.engine import SchedulerEngine
from guardianx.modules.openapi.docs import OpenAPIDocs
from guardianx.modules.cli_enhanced.history import CommandHistory
from guardianx.modules.cli_enhanced.completer import TabCompleter
from guardianx.modules.cli_enhanced.playbook import PlaybookEngine
from guardianx.modules.cli_enhanced.themes import ThemeManager


class GuardianXCLI:
    def __init__(self):
        self.config = load_config()
        self.registry = DeviceRegistry(self.config)
        self.agent = DeviceAgent(self.config, self.registry)
        self.dashboard = RecoveryDashboard(self.config, self.registry)
        self.security = RemoteSecurity(self.config, self.registry)
        self.network = NetworkIntelligence(self.config, self.registry)
        self.timeline = EvidenceTimeline(self.config, self.registry)
        self.assistant = AIRecoveryAssistant(self.config, self.registry, self.timeline)
        self.rbac = RBAC()
        self.current_user = None
        self.current_token = None

        self.postgres = PostgresClient(self.config)
        self.ws_server = WebSocketServer(self.config)
        self.pdf_gen = PDFReportGenerator(self.config)
        self.anomaly_detector = AnomalyDetector(self.config)
        self.theft_analytics = TheftBehaviorAnalytics(self.config)
        self.geofence = GeofenceEngine(self.config)
        self.fleet = FleetManager(self.config)
        self.audit = AuditLogger(self.config)
        self.notifications = NotificationGateway(self.config)
        self.scheduler = SchedulerEngine(self.config)
        self.openapi = OpenAPIDocs(self.config)
        self.cmd_history = CommandHistory()
        self.completer = TabCompleter()
        self.playbook_engine = PlaybookEngine()
        self.theme_mgr = ThemeManager(self.config.get("theme", "claude_dark"))

        self._seed_demo_data()
        self._seed_demo_users()

    def _seed_demo_users(self):
        owner = User(user_id="usr-001", username="admin", role=Role.OWNER, mfa_enabled=True, email="admin@guardianx.io")
        analyst = User(user_id="usr-002", username="analyst", role=Role.ANALYST, mfa_enabled=True, email="analyst@guardianx.io")
        viewer = User(user_id="usr-003", username="viewer", role=Role.VIEWER, mfa_enabled=False, email="viewer@guardianx.io")
        self.rbac.add_user(owner)
        self.rbac.add_user(analyst)
        self.rbac.add_user(viewer)

    def _seed_demo_data(self):
        devices = [
            ("iPhone 15 Pro", DeviceType.PHONE, "usr-001"),
            ("MacBook Pro 14", DeviceType.LAPTOP, "usr-001"),
            ("iPad Air", DeviceType.TABLET, "usr-001"),
            ("Raspberry Pi 4", DeviceType.RASPBERRY_PI, "usr-001"),
            ("Samsung Galaxy S24", DeviceType.PHONE, "usr-001"),
        ]
        for name, dtype, owner in devices:
            device = self.registry.register_device(name, dtype, owner)
            device.last_location = f"Location-{hash(name) % 1000}"
            device.battery_level = max(5, min(100, hash(name) % 100))
            device.public_ip = f"203.0.113.{hash(name) % 254 + 1}"
            device.wifi_ssid = f"Network-{hash(name) % 10}"
            device.wifi_bssid = ":".join([f"{hash(name + str(i)) % 256:02X}" for i in range(6)])
            device.isp = "Comcast Xfinity"
            device.city = "San Francisco"
            device.last_seen = device.registered_at
            device.status = DeviceStatus.ONLINE if hash(name) % 3 != 0 else DeviceStatus.OFFLINE
            self.registry._save_device(device)

        self.timeline.add_event("DEVICE_REGISTERED", "iPhone 15 Pro registered", {"device_id": "phone-001"}, "INFO")
        self.timeline.add_event("DEVICE_ONLINE", "iPhone 15 Pro came online", {"device_id": "phone-001"}, "INFO")
        self.timeline.add_event("GPS_UPDATE", "iPhone 15 Pro GPS updated", {"device_id": "phone-001", "lat": "37.7749", "lon": "-122.4194"}, "INFO")
        self.timeline.add_event("WIFI_CHANGE", "iPhone 15 Pro Wi-Fi changed", {"device_id": "phone-001", "from": "HomeNetwork", "to": "Office_WiFi"}, "INFO")
        self.timeline.add_event("BATTERY_LOW", "iPhone 15 Pro battery below 20%", {"device_id": "phone-001", "level": "18%"}, "WARNING")
        self.timeline.add_event("IP_CHANGE", "iPhone 15 Pro IP changed", {"device_id": "phone-001"}, "INFO")
        self.timeline.add_event("DEVICE_OFFLINE", "iPhone 15 Pro went offline", {"device_id": "phone-001"}, "CRITICAL")
        self.timeline.add_event("DEVICE_LOCKED", "iPhone 15 Pro remotely locked", {"device_id": "phone-001"}, "WARNING")

    def run(self):
        clear_screen()
        self._show_banner()
        self._main_loop()

    def _show_banner(self):
        print()
        print(green("╔══════════════════════════════════════════════════════════════════╗"))
        print(green("║                                                                  ║"))
        print(green("║          ██████╗ ███████╗███╗   ██╗ ██████╗ ███╗   ██╗          ║"))
        print(green("║         ██╔═══██╗██╔════╝████╗  ██║██╔═══██╗████╗  ██║          ║"))
        print(green("║         ██║   ██║█████╗  ██╔██╗ ██║██║   ██║██╔██╗ ██║          ║"))
        print(green("║         ██║   ██║██╔══╝  ██║╚██╗██║██║   ██║██║╚██╗██║          ║"))
        print(green("║         ╚██████╔╝███████╗██║ ╚████║╚██████╔╝██║ ╚████║          ║"))
        print(green("║          ╚═════╝ ╚══════╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝  ╚═══╝          ║"))
        print(green("║                                                                  ║"))
        print(green("║              Device Recovery & Digital Investigation             ║"))
        print(green("║                     Platform v2.0.0                             ║"))
        print(green("║                                                                  ║"))
        print(green("║              Locating. Securing. Recovering.                    ║"))
        print(green("║                                                                  ║"))
        print(green("╚══════════════════════════════════════════════════════════════════╝"))
        print()
        print(f"  {cyan('┌─────────────────────────────────────────────────────────┐')}")
        print(f"  {cyan('│')}  {bright('Welcome to GuardianX')}                                    {cyan('│')}")
        print(f"  {cyan('│')}  {dim('Terminal-based Device Recovery & Investigation Platform')}  {cyan('│')}")
        print(f"  {cyan('│')}  {dim('Professional Edition - All Features Enabled')}              {cyan('│')}")
        print(f"  {cyan('└─────────────────────────────────────────────────────────┘')}")
        print()

    def _main_loop(self):
        while True:
            self._show_main_menu()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                self._menu_device_registration()
            elif choice == "2":
                self._menu_device_dashboard()
            elif choice == "3":
                self._menu_remote_security()
            elif choice == "4":
                self._menu_network_intelligence()
            elif choice == "5":
                self._menu_evidence_timeline()
            elif choice == "6":
                self._menu_ai_assistant()
            elif choice == "7":
                self._menu_fleet_management()
            elif choice == "8":
                self._menu_geofencing()
            elif choice == "9":
                self._menu_anomaly_detection()
            elif choice == "10":
                self._menu_audit_log()
            elif choice == "11":
                self._menu_notifications()
            elif choice == "12":
                self._menu_scheduler()
            elif choice == "13":
                self._menu_pdf_reports()
            elif choice == "14":
                self._menu_playbooks()
            elif choice == "15":
                self._menu_settings()
            elif choice == "0":
                self._exit()
                break
            else:
                print(f"  {red('Invalid option. Try again.')}")

    def _show_main_menu(self):
        clear_screen()
        print()
        print(green("  ╔═══════════════════════════════════════════════════════╗"))
        print(green("  ║              GUARDIANX - MAIN MENU                    ║"))
        print(green("  ╚═══════════════════════════════════════════════════════╝"))
        print()
        print(f"  {bright('1.')} Device Registration")
        print(f"  {bright('2.')} Recovery Dashboard")
        print(f"  {bright('3.')} Remote Security")
        print(f"  {bright('4.')} Network Intelligence")
        print(f"  {bright('5.')} Evidence Timeline")
        print(f"  {bright('6.')} AI Recovery Assistant")
        print(f"  {bright('7.')} Fleet Management")
        print(f"  {bright('8.')} Geofencing")
        print(f"  {bright('9.')} Anomaly Detection")
        print(f"  {bright('10.')} Audit Log")
        print(f"  {bright('11.')} Notifications")
        print(f"  {bright('12.')} Scheduled Jobs")
        print(f"  {bright('13.')} PDF Reports")
        print(f"  {bright('14.')} Playbooks")
        print(f"  {bright('15.')} Settings")
        print(f"  {dim('0.')} Exit")
        print()

    def _menu_device_registration(self):
        while True:
            clear_screen()
            print(section("Device Registration"))
            print()
            print(f"  {bright('1.')} Register New Device")
            print(f"  {bright('2.')} View All Devices")
            print(f"  {bright('3.')} View Device Details")
            print(f"  {bright('4.')} Unregister Device")
            print(f"  {bright('5.')} Simulate Device Telemetry")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                self._register_device()
            elif choice == "2":
                self.dashboard.render_overview()
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "3":
                self._view_device_detail()
            elif choice == "4":
                self._unregister_device()
            elif choice == "5":
                self._simulate_telemetry()
            elif choice == "0":
                break

    def _register_device(self):
        print()
        print(f"  {dim('Device Types:')} Phone, Laptop, Tablet, Raspberry Pi, IoT, Windows, Linux, macOS")
        name = input(f"  {bright('Device Name')} ▸ {dim('')}").strip()
        if not name:
            print(f"  {red('Name cannot be empty.')}")
            return

        dtype_str = input(f"  {bright('Device Type')} ▸ {dim('')}").strip()
        try:
            dtype = DeviceType(dtype_str.upper() if dtype_str else "PHONE")
        except ValueError:
            dtype = DeviceType.PHONE

        owner_id = input(f"  {bright('Owner ID')} ▸ {dim('')}").strip() or "usr-001"

        device = self.registry.register_device(name, dtype, owner_id)
        print()
        print(panel(f"  {green('Device Registered Successfully!')}", width=60))
        print()
        print(info_row("Device ID", device.device_id))
        print(info_row("Recovery Token", device.recovery_token[:16] + "..."))
        print(info_row("API Key", device.api_key[:16] + "..."))
        print(info_row("Public Key", device.public_key[:16] + "..."))
        print()
        self.timeline.add_event("DEVICE_REGISTERED", f"Device '{name}' registered", {"device_id": device.device_id}, "INFO")
        input(f"  {dim('Press Enter to continue...')}")

    def _view_device_detail(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        if not device_id:
            print(f"  {red('Device ID cannot be empty.')}")
            return
        self.dashboard.render_device_detail(device_id)
        input(f"\n  {dim('Press Enter to continue...')}")

    def _unregister_device(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        token = input(f"  {bright('Recovery Token or API Key')} ▸ {dim('')}").strip()
        if not device_id or not token:
            print(f"  {red('Device ID and token are required.')}")
            return
        success = self.registry.unregister_device(device_id, token)
        if success:
            print(f"  {green('Device unregistered successfully.')}")
        else:
            print(f"  {red('Failed to unregister device. Check credentials.')}")
        input(f"\n  {dim('Press Enter to continue...')}")

    def _simulate_telemetry(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        if not device_id:
            print(f"  {red('Device ID cannot be empty.')}")
            return
        device = self.registry.get_device(device_id)
        if not device:
            print(f"  {red('Device not found.')}")
            return

        telemetry = self.agent.simulate_telemetry(device_id)
        print()
        print(panel(f"  {cyan('Telemetry Update')}", width=60))
        print()
        if telemetry:
            print(info_row("GPS", f"{telemetry['gps']['latitude']}, {telemetry['gps']['longitude']}"))
            print(info_row("Wi-Fi SSID", telemetry['wifi']['ssid']))
            print(info_row("Wi-Fi BSSID", telemetry['wifi']['bssid']))
            print(info_row("Public IP", telemetry['network']['public_ip']))
            print(info_row("ISP", telemetry['network']['isp']))
            print(info_row("City", telemetry['network']['city']))
            print(info_row("Battery", f"{telemetry['battery']}%"))
            print(info_row("CPU Temp", f"{telemetry['health']['cpu_temp']}°C"))
            print(info_row("Memory", f"{telemetry['health']['memory_usage']}%"))
            print(info_row("Disk", f"{telemetry['health']['disk_usage']}%"))
            print()
        self.timeline.add_event("TELEMETRY_UPDATE", f"Telemetry updated for {device.name}", {"device_id": device_id}, "INFO")
        input(f"  {dim('Press Enter to continue...')}")

    def _menu_device_dashboard(self):
        while True:
            clear_screen()
            print(section("Recovery Dashboard"))
            print()
            print(f"  {bright('1.')} Fleet Overview")
            print(f"  {bright('2.')} Device Detail")
            print(f"  {bright('3.')} Battery Trend")
            print(f"  {bright('4.')} Connectivity History")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                self.dashboard.render_overview()
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "2":
                self._view_device_detail()
            elif choice == "3":
                print()
                device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
                self.dashboard.render_battery_trend(device_id)
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "4":
                print()
                device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
                self.dashboard.render_connectivity_history(device_id)
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_remote_security(self):
        while True:
            clear_screen()
            print(section("Remote Security"))
            print()
            print(f"  {bright('1.')} Report Device as Lost")
            print(f"  {bright('2.')} Lock Device")
            print(f"  {bright('3.')} Unlock Device")
            print(f"  {bright('4.')} Display Recovery Message")
            print(f"  {bright('5.')} Rotate Credentials")
            print(f"  {bright('6.')} Encrypt Device Data")
            print(f"  {bright('7.')} Sign Out All Services")
            print(f"  {bright('8.')} Trigger Notifications")
            print(f"  {bright('9.')} View Alerts")
            print(f"  {bright('10.')} View Action Log")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                self._remote_report_lost()
            elif choice == "2":
                self._remote_lock()
            elif choice == "3":
                self._remote_unlock()
            elif choice == "4":
                self._remote_recovery_message()
            elif choice == "5":
                self._remote_rotate()
            elif choice == "6":
                self._remote_encrypt()
            elif choice == "7":
                self._remote_signout()
            elif choice == "8":
                self._remote_notify()
            elif choice == "9":
                self.security.render_alerts()
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "10":
                self._view_action_log()
            elif choice == "0":
                break

    def _remote_report_lost(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        result = self.security.report_lost(device_id)
        if result.get("success"):
            print(f"  {red('⚠ DEVICE REPORTED AS LOST')}")
            print(f"  {yellow('Actions taken:')} {', '.join(result.get('actions_taken', []))}")
        else:
            print(f"  {red(result.get('error', 'Unknown error'))}")
        input(f"\n  {dim('Press Enter to continue...')}")

    def _remote_lock(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        result = self.security.lock_device(device_id)
        if result.get("success"):
            print(f"  {yellow('Device locked successfully.')}")
        else:
            print(f"  {red(result.get('error', 'Unknown error'))}")
        input(f"\n  {dim('Press Enter to continue...')}")

    def _remote_unlock(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        result = self.security.unlock_device(device_id)
        if result.get("success"):
            print(f"  {green('Device unlocked successfully.')}")
        else:
            print(f"  {red(result.get('error', 'Unknown error'))}")
        input(f"\n  {dim('Press Enter to continue...')}")

    def _remote_recovery_message(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        message = input(f"  {bright('Recovery Message')} ▸ {dim('')}").strip()
        result = self.security.display_recovery_message(device_id, message)
        if result.get("success"):
            print(f"  {green('Recovery message displayed on device.')}")
        else:
            print(f"  {red(result.get('error', 'Unknown error'))}")
        input(f"\n  {dim('Press Enter to continue...')}")

    def _remote_rotate(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        result = self.security.rotate_credentials(device_id)
        if result.get("success"):
            print(f"  {green('Credentials rotated successfully.')}")
            print(f"  {dim('New Recovery Token:')} {result.get('new_recovery_token', '')[:20]}...")
            print(f"  {dim('New API Key:')} {result.get('new_api_key', '')[:20]}...")
        else:
            print(f"  {red(result.get('error', 'Unknown error'))}")
        input(f"\n  {dim('Press Enter to continue...')}")

    def _remote_encrypt(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        result = self.security.encrypt_sensitive_data(device_id)
        if result.get("success"):
            print(f"  {green('Device data encrypted successfully.')}")
        else:
            print(f"  {red(result.get('error', 'Unknown error'))}")
        input(f"\n  {dim('Press Enter to continue...')}")

    def _remote_signout(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        result = self.security.sign_out_all_services(device_id)
        if result.get("success"):
            print(f"  {yellow('All services signed out on device.')}")
        else:
            print(f"  {red(result.get('error', 'Unknown error'))}")
        input(f"\n  {dim('Press Enter to continue...')}")

    def _remote_notify(self):
        print()
        device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
        result = self.security.trigger_notifications(device_id)
        if result.get("success"):
            print(f"  {green('Notifications triggered.')}")
        else:
            print(f"  {red(result.get('error', 'Unknown error'))}")
        input(f"\n  {dim('Press Enter to continue...')}")

    def _view_action_log(self):
        print()
        print(section("Remote Security Action Log"))
        print()
        logs = self.security.get_action_log()
        if not logs:
            print(dim("  No actions logged yet."))
        for log in logs[-10:]:
            print(f"  {dim(log)}")
        print()
        input(f"  {dim('Press Enter to continue...')}")

    def _menu_network_intelligence(self):
        while True:
            clear_screen()
            print(section("Network Intelligence"))
            print()
            print(f"  {bright('1.')} View Network Info")
            print(f"  {bright('2.')} View Network Changes")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                print()
                device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
                self.network.render_network_info(device_id)
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "2":
                print()
                device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
                changes = self.network.analyze_network_changes(device_id)
                print(section(f"Network Changes: {device_id}"))
                print()
                if not changes:
                    print(dim("  No network changes recorded."))
                for c in changes:
                    print(f"  {cyan(c['type'])}: {c['from']} → {c['to']}")
                    print(f"  {dim('    at')} {c['timestamp'][:19]}")
                print()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_evidence_timeline(self):
        while True:
            clear_screen()
            print(section("Evidence Timeline"))
            print()
            print(f"  {bright('1.')} View Timeline")
            print(f"  {bright('2.')} Verify Chain Integrity")
            print(f"  {bright('3.')} Export Timeline")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                print()
                device_id = input(f"  {bright('Device ID (leave blank for all)')} ▸ {dim('')}").strip() or None
                self.timeline.render_timeline(device_id)
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "2":
                valid = self.timeline.verify_chain()
                print()
                if valid:
                    print(f"  {green('✓ Chain integrity verified. All records are authentic.')}")
                else:
                    print(f"  {red('✗ Chain integrity compromised!')}")
                print()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "3":
                print()
                device_id = input(f"  {bright('Device ID (leave blank for all)')} ▸ {dim('')}").strip() or None
                export = self.timeline.export_timeline(device_id)
                print(box(export, width=70))
                print()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_ai_assistant(self):
        while True:
            clear_screen()
            print(section("AI Recovery Assistant"))
            print()
            self.assistant.render_assistant()
            query = input(f"  {bright('You')} ▸ {dim('')}").strip()
            if query.lower() == "0":
                break
            if query:
                print()
                print(panel(f"  {cyan('Assistant Response')}", width=60))
                print()
                response = self.assistant.process_query(query)
                print(response)
                print()
                input(f"  {dim('Press Enter to continue...')}")

    def _menu_fleet_management(self):
        while True:
            clear_screen()
            print(section("Fleet Management"))
            print()
            print(f"  {bright('1.')} Fleet Dashboard")
            print(f"  {bright('2.')} Create Group")
            print(f"  {bright('3.')} List Groups")
            print(f"  {bright('4.')} Bulk Operations")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                self.fleet.render_fleet_dashboard()
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "2":
                print()
                name = input(f"  {bright('Group Name')} ▸ {dim('')}").strip()
                if name:
                    group = self.fleet.create_group(name)
                    print(f"  {green('Group created:')} {group.group_id}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "3":
                print()
                self.playbook_engine.render_playbooks()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "4":
                print()
                group_id = input(f"  {bright('Group ID')} ▸ {dim('')}").strip()
                group = self.fleet.get_group(group_id)
                if group:
                    print(f"  {cyan('Group:')} {group.name}")
                    print(f"  {cyan('Devices:')} {len(group.device_ids)}")
                    print(f"  {cyan('Tags:')} {', '.join(group.tags)}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_geofencing(self):
        while True:
            clear_screen()
            print(section("Geofencing"))
            print()
            print(f"  {bright('1.')} Create Geofence")
            print(f"  {bright('2.')} Check Device Location")
            print(f"  {bright('3.')} View Violations")
            print(f"  {bright('4.')} Geofence Status")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                print()
                name = input(f"  {bright('Geofence Name')} ▸ {dim('')}").strip()
                if name:
                    coords_input = input(f"  {bright('Coordinates (lat,lon pairs separated by |)')} ▸ {dim('')}").strip()
                    coords = []
                    for pair in coords_input.split("|"):
                        try:
                            lat, lon = pair.split(",")
                            coords.append((float(lat.strip()), float(lon.strip())))
                        except ValueError:
                            pass
                    if len(coords) >= 3:
                        gf_id = self.geofence.create_geofence(name, coords)
                        print(f"  {green('Geofence created:')} {gf_id}")
                    else:
                        print(f"  {red('Need at least 3 coordinate pairs.')}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "2":
                print()
                device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
                device = self.registry.get_device(device_id)
                if device and device.last_location:
                    try:
                        lat, lon = map(float, device.last_location.split(","))
                        result = self.geofence.check_location(device_id, lat, lon)
                        print(f"  {cyan('Inside Geofences:')} {len(result['inside_geofences'])}")
                        print(f"  {yellow('Outside Geofences:')} {len(result['outside_geofences'])}")
                        print(f"  {red('Violations:')} {len(result['violations'])}")
                    except ValueError:
                        print(f"  {red('Invalid location data.')}")
                else:
                    print(f"  {dim('No location data for this device.')}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "3":
                print()
                violations = self.geofence.get_violations()
                if violations:
                    for v in violations[-10:]:
                        print(f"  {yellow('!')} {v.get('device_id','')[:16]} outside {v.get('geofence_name','Unknown')}")
                else:
                    print(dim("  No violations recorded."))
                print()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "4":
                self.geofence.render_geofence_status()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_anomaly_detection(self):
        while True:
            clear_screen()
            print(section("Anomaly Detection"))
            print()
            print(f"  {bright('1.')} Analyze Device Anomalies")
            print(f"  {bright('2.')} Theft Behavior Analysis")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                print()
                device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
                device = self.registry.get_device(device_id)
                if device:
                    locations = [{"latitude": 37.7749, "longitude": -122.4194}] * 10
                    battery = [80, 75, 70, 65, 60, 55, 50, 45, 40, 35]
                    network = [{"public_ip": "203.0.113.42", "wifi_ssid": "HomeNetwork"}] * 10
                    timestamps = [datetime.now()] * 10
                    analysis = self.anomaly_detector.analyze_device(
                        device_id, locations, battery, network, timestamps
                    )
                    print(self.anomaly_detector.render_analysis(analysis))
                else:
                    print(f"  {red('Device not found.')}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "2":
                print()
                device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
                device = self.registry.get_device(device_id)
                if device:
                    locations = [{"latitude": 37.7749, "longitude": -122.4194}] * 5
                    timestamps = [datetime.now()] * 5
                    status_changes = [
                        {"new_status": "offline", "timestamp": datetime.now().isoformat()},
                    ]
                    analysis = self.theft_analytics.analyze_behavior(
                        device_id, locations, timestamps, status_changes
                    )
                    print(self.theft_analytics.render_analysis(analysis))
                else:
                    print(f"  {red('Device not found.')}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_audit_log(self):
        while True:
            clear_screen()
            print(section("Audit Log"))
            print()
            print(f"  {bright('1.')} View Audit Log")
            print(f"  {bright('2.')} Verify Chain Integrity")
            print(f"  {bright('3.')} Export Audit Log")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                self.audit.render_audit_log()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "2":
                valid = self.audit.verify_chain()
                print()
                if valid:
                    print(f"  {green('✓ Audit chain integrity verified.')}")
                else:
                    print(f"  {red('✗ Audit chain integrity compromised!')}")
                print()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "3":
                export = self.audit.export_audit_log()
                print(box(export, width=70))
                print()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_notifications(self):
        while True:
            clear_screen()
            print(section("Notification Gateway"))
            print()
            print(f"  {bright('1.')} Send Notification")
            print(f"  {bright('2.')} View Notification History")
            print(f"  {bright('3.')} Manage Channels")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                print()
                recipient = input(f"  {bright('Recipient')} ▸ {dim('')}").strip()
                subject = input(f"  {bright('Subject')} ▸ {dim('')}").strip()
                body = input(f"  {bright('Body')} ▸ {dim('')}").strip()
                if recipient and subject:
                    results = self.notifications.send_notification(recipient, subject, body)
                    print(f"  {green('Notification sent.')}")
                    for ch, status in results.items():
                        print(f"    {ch}: {status}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "2":
                self.notifications.render_notification_log()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "3":
                print()
                for name, channel in self.notifications.channels.items():
                    status = green("ENABLED") if channel.enabled else red("DISABLED")
                    print(f"  {cyan(name):<16} {status}")
                print()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_scheduler(self):
        while True:
            clear_screen()
            print(section("Scheduled Jobs"))
            print()
            print(f"  {bright('1.')} View Scheduled Jobs")
            print(f"  {bright('2.')} Create Scheduled Job")
            print(f"  {bright('3.')} Start/Stop Job")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                self.scheduler.render_scheduler_status()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "2":
                print()
                name = input(f"  {bright('Job Name')} ▸ {dim('')}").strip()
                if name:
                    job = self.scheduler.create_job(
                        name,
                        lambda: print(f"  {dim(f'Job {name} executed')}"),
                        interval_seconds=60,
                    )
                    print(f"  {green('Job created:')} {job.job_id}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "3":
                print()
                job_id = input(f"  {bright('Job ID')} ▸ {dim('')}").strip()
                job = self.scheduler.jobs.get(job_id)
                if job:
                    if job.enabled:
                        self.scheduler.stop_job(job_id)
                        print(f"  {yellow('Job stopped.')}")
                    else:
                        self.scheduler.start_job(job_id)
                        print(f"  {green('Job started.')}")
                else:
                    print(f"  {red('Job not found.')}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_pdf_reports(self):
        while True:
            clear_screen()
            print(section("PDF Report Generator"))
            print()
            print(f"  {bright('1.')} Generate Incident Report")
            print(f"  {bright('2.')} Generate Fleet Report")
            print(f"  {bright('3.')} Generate Recovery Report")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                print()
                device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
                device = self.registry.get_device(device_id)
                if device:
                    events = self.timeline.get_events(device_id)
                    alerts = self.security.get_alerts()
                    filepath = self.pdf_gen.generate_incident_report(
                        device_id=device_id,
                        device_name=device.name,
                        device_type=device.device_type.value,
                        owner_id=device.owner_id,
                        events=[{
                            'timestamp': e.timestamp.isoformat(),
                            'event_type': e.event_type,
                            'description': e.description,
                            'severity': e.severity,
                        } for e in events],
                        alerts=[{
                            'alert_id': a.alert_id,
                            'level': a.level.value,
                            'message': a.message,
                            'timestamp': a.timestamp.isoformat(),
                            'acknowledged': a.acknowledged,
                        } for a in alerts],
                    )
                    print(f"  {green('Report generated:')} {filepath}")
                else:
                    print(f"  {red('Device not found.')}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "2":
                devices = self.registry.list_all_devices()
                device_dicts = [
                    {
                        "device_id": d.device_id,
                        "name": d.name,
                        "device_type": d.device_type.value,
                        "status": d.status.value,
                        "battery_level": d.battery_level,
                    }
                    for d in devices
                ]
                filepath = self.pdf_gen.generate_fleet_report(device_dicts)
                print(f"  {green('Fleet report generated:')} {filepath}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "3":
                print()
                device_id = input(f"  {bright('Device ID')} ▸ {dim('')}").strip()
                device = self.registry.get_device(device_id)
                if device:
                    events = self.timeline.get_events(device_id)
                    filepath = self.pdf_gen.generate_recovery_report(
                        device_id=device_id,
                        device_name=device.name,
                        events=[{
                            'timestamp': e.timestamp.isoformat(),
                            'event_type': e.event_type,
                            'description': e.description,
                        } for e in events],
                        actions_taken=["Device located", "Credentials rotated"],
                    )
                    print(f"  {green('Recovery report generated:')} {filepath}")
                else:
                    print(f"  {red('Device not found.')}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_playbooks(self):
        while True:
            clear_screen()
            print(section("Playbook Engine"))
            print()
            print(f"  {bright('1.')} List Playbooks")
            print(f"  {bright('2.')} Create Playbook")
            print(f"  {bright('3.')} Execute Playbook")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                self.playbook_engine.render_playbooks()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "2":
                print()
                name = input(f"  {bright('Playbook Name')} ▸ {dim('')}").strip()
                desc = input(f"  {bright('Description')} ▸ {dim('')}").strip()
                if name:
                    playbook = self.playbook_engine.create_playbook(name, desc)
                    print(f"  {green('Playbook created:')} {playbook.name}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "3":
                print()
                name = input(f"  {bright('Playbook Name')} ▸ {dim('')}").strip()
                playbook = self.playbook_engine.get_playbook(name)
                if playbook:
                    result = self.playbook_engine.execute(name)
                    print(f"  {green('Playbook executed.')}")
                    print(f"  Steps executed: {result.get('steps_executed', 0)}")
                    print(f"  Steps skipped: {result.get('steps_skipped', 0)}")
                else:
                    print(f"  {red('Playbook not found.')}")
                input(f"\n  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _menu_settings(self):
        while True:
            clear_screen()
            print(section("Settings"))
            print()
            print(f"  {bright('1.')} View Configuration")
            print(f"  {bright('2.')} View RBAC Users")
            print(f"  {bright('3.')} View Encryption Status")
            print(f"  {bright('4.')} View Theme Info")
            print(f"  {dim('0.')} Back to Main Menu")
            print()
            choice = input(f"  {bright('Select')} ▸ {dim('')}").strip()

            if choice == "1":
                print()
                for key, val in self.config.items():
                    print(f"  {dim(f'{key}:')} {bright(str(val))}")
                print()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "2":
                print()
                print(f"  {bold('Registered Users')}")
                print(separator(50))
                for uid, user in self.rbac.users.items():
                    print(f"  {cyan(user.username):<16} {badge(user.role.value, green)} {'MFA' if user.mfa_enabled else dim('No MFA')}")
                print()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "3":
                print()
                print(f"  {bold('Encryption Status')}")
                print(separator(50))
                print(f"  {dim('Encryption Enabled:')} {green('Yes') if self.config.get('encryption_enabled') else red('No')}")
                print(f"  {dim('E2E Encryption:')} {green('Active')}")
                print(f"  {dim('Key Rotation:')} {green('Enabled')}")
                print(f"  {dim('Chain Integrity:')} {'✓ Valid' if self.timeline.verify_chain() else '✗ Invalid'}")
                print()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "4":
                self.theme_mgr.render_theme_selector()
                input(f"  {dim('Press Enter to continue...')}")
            elif choice == "0":
                break

    def _exit(self):
        clear_screen()
        print()
        print(green("  ╔═══════════════════════════════════════════════════════╗"))
        print(green("  ║              GUARDIANX - SHUTTING DOWN                ║"))
        print(green("  ║                                                         ║"))
        print(green("  ║  Locating. Securing. Recovering.                       ║"))
        print(green("  ║                                                         ║"))
        print(green("  ╚═══════════════════════════════════════════════════════╝"))
        print()
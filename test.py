#NEXT STATION
import sys
import os
import shutil
import json
import socket
import datetime
import ctypes
import time
import psutil
import subprocess
from enum import Enum
from PyQt5.QtWidgets import QApplication, QWidget, QFileDialog, QColorDialog, QToolButton, QLabel, QInputDialog
from PyQt5.QtCore import Qt, QTimer
from PyQt5.uic import loadUi
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtCore import QSize, QPropertyAnimation, QEasingCurve
from qfluentwidgets import FluentWindow, NavigationItemPosition, setTheme, Theme, LineEdit,FluentIcon, FluentIconBase, MessageBox, QColor, setThemeColor, InfoBar, InfoBarPosition, ColorDialog, SwitchButton, SplashScreen, BreadcrumbBar, MessageBoxBase, SubtitleLabel,PasswordLineEdit
from qfluentwidgets import FluentIcon as FIF
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QHBoxLayout, QVBoxLayout
from qfluentwidgets import SimpleCardWidget
import winreg

setThemeColor(QColor(0, 120, 212))



# ===================== 【修复1】全局路径：打包兼容（核心） =====================
# 兼容 PyInstaller 打包：exe 运行目录作为根路径
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)  # 打包后
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # 开发时

UI_DIR = os.path.join(BASE_DIR, "NEXT STUDIOS","Program Files", "NEXT STATION", "Resource Files", "UIs")
SOURCE_FILE = os.path.join(BASE_DIR, "NEXT STUDIOS")
TARGET_PATH = r"D:/"
ICON_ROOT = os.path.join(BASE_DIR, "NEXT STUDIOS", "Program Files", "NEXT STATION", "Resource Files", "Photos")
MANAGE_ICON_PATH = os.path.join(ICON_ROOT, "manage.png")

# 迷你世界路径配置
MINIWORLD_GAME_DIR = os.path.join(BASE_DIR, "NEXT STUDIOS", "Program Files", "NEXT STATION", "Resource Files", "Games", "MiniWorld")
MINIWORLD_EXE_PATH = os.path.join(MINIWORLD_GAME_DIR, "miniworldgameguan110", "MicroMiniNew.exe")
MINIWORLD_INSTALLER_PATH = os.path.join(MINIWORLD_GAME_DIR, "miniworld_installer.exe")

user = "user"
MC_time = 'None'
source_dir = r"D:/MC/.minecraft/versions/微机课1.20.1/saves"
target_dir = r"D:/MC存档备份"
MC_FOLDER = r"D:/MC"
password = None
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")

# ===================== 许可证时长规则配置 =====================
MC_LICENSE_RULE = {
    "Basic 基础版": 7,
    "Standard 标准版": 7,
    "Pro 高级版": 7,
    "VIP": 21,
    "SVIP": 42,
    "XVIP": 63,
    "UVIP": 999999,
    "无": 0
}

MINI_LICENSE_RULE = {
    "Basic 基础版": 7,
    "Standard 标准版": 7,
    "Pro 高级版": 7,
    "Basic 基础五次卡": 35,
    "Standard 标准五次卡": 35,
    "Pro 高级五次卡": 35,
    "无": 0
}

# ===================== 图标与配置存储工具 =====================
class SingleIcon(FluentIconBase, Enum):
    MY_ICON = "icon"
    def path(self, _=None):
        return MANAGE_ICON_PATH

def get_config_path():
    return CONFIG_FILE

def save_config(data):
    try:
        with open(get_config_path(), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        return True
    except:
        return False

def load_config():
    try:
        with open(get_config_path(), "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        # 【修复2】致命语法错误：分号; 改为逗号,
        default_config = {
            "username": "",
            "minecraft_pass": "无",
            "miniworld_pass": "无",
            "ultimate_extras": False,
            "minecraft_activate_time": 0,
            "minecraft_expire_time": 0,
            "miniworld_activate_time": 0,
            "miniworld_expire_time": 0,
            "password": None
        }
        save_config(default_config)
        return default_config
    except:
        return {
            "username": "",
            "minecraft_pass": "无",
            "miniworld_pass": "无",
            "ultimate_extras": False,
            "minecraft_activate_time": 0,
            "minecraft_expire_time": 0,
            "miniworld_activate_time": 0,
            "miniworld_expire_time": 0,
            "password": None
        }

# 全局配置变量
config_data = load_config()
username = config_data.get("username", "")
minecraft_pass = config_data.get("minecraft_pass", "无")
miniworld_pass = config_data.get("miniworld_pass", "无")
ultimate_extras = config_data.get("ultimate_extras", False)
minecraft_activate_time = config_data.get("minecraft_activate_time", 0)
minecraft_expire_time = config_data.get("minecraft_expire_time", 0)
miniworld_activate_time = config_data.get("miniworld_activate_time", 0)
miniworld_expire_time = config_data.get("miniworld_expire_time", 0)

# ===================== 工具函数 =====================
def get_now_timestamp():
    return int(datetime.datetime.now().timestamp())

def kill_process_fast(process_names):
    try:
        for name in process_names:
            subprocess.call(
                f'taskkill /F /T /IM "{name}"',
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=0x08000000
            )
    except:
        pass

def kill_minecraft_process():
    kill_process_fast([
        "Plain Craft Launcher 2.exe",
        "javaw.exe",
        "java.exe"
    ])

def kill_miniworld_process():
    kill_process_fast([
        "MicroMiniNew.exe",
        "miniworld.exe",
        "MiniWorld.exe"
    ])

def check_license_expire():
    global minecraft_pass, miniworld_pass, config_data
    now = get_now_timestamp()
    mc_expired = False
    mini_expired = False

    if minecraft_pass not in ("无", "UVIP"):
        if now >= minecraft_expire_time and minecraft_expire_time != 0:
            mc_expired = True
            minecraft_pass = "无"
            config_data["minecraft_pass"] = "无"
            config_data["minecraft_activate_time"] = 0
            config_data["minecraft_expire_time"] = 0
            kill_minecraft_process()
            save_config(config_data)

    if miniworld_pass != "无":
        if now >= miniworld_expire_time and miniworld_expire_time != 0:
            mini_expired = True
            miniworld_pass = "无"
            config_data["miniworld_pass"] = "无"
            config_data["miniworld_activate_time"] = 0
            config_data["miniworld_expire_time"] = 0
            kill_miniworld_process()
            save_config(config_data)

    return mc_expired, mini_expired

# ===================== 【修复3】UI加载：路径不存在时报错，不闪退 =====================
class BasePage(QWidget):
    def __init__(self, ui_name, parent=None):
        super().__init__(parent)
        self.ui_name = ui_name
        self.load_ui()

    def load_ui(self):
        ui_path = os.path.join(UI_DIR, self.ui_name)
        # 路径校验：不存在就弹窗提示
        if not os.path.exists(ui_path):
            MessageBox("错误", f"UI文件丢失：\n{ui_path}", self).exec()
            return
        try:
            loadUi(ui_path, self)
        except Exception as e:
            MessageBox("UI加载失败", f"加载 {self.ui_name} 失败：\n{str(e)}", self).exec()

class MyIcon(FluentIconBase, Enum):
    SHIELD = "shield"

    def path(self, theme=None):
        return os.path.join(
            BASE_DIR,
            "NEXT STUDIOS",
            "Program Files",
            "NEXT STATION",
            "Resource Files",
            "Photos",
            "shield.png"   # 你的图片名字
        )

class Win11SettingCard(SimpleCardWidget):
    clicked = pyqtSignal()

# --------------------------
# 【正确写法】自定义图标类（兼容你的卡片）
# --------------------------
    from enum import Enum
    from qfluentwidgets import FluentIconBase



    def __init__(self, icon, title, content, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(70)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 12, 20, 12)
        layout.setSpacing(16)

        # 图标
        icon_lbl = QLabel()
        icon_lbl.setPixmap(icon.icon().pixmap(24, 24))

        # 标题 + 描述
        text_layout = QVBoxLayout()
        text_layout.setSpacing(3)

        title_lbl = QLabel(title)
        title_lbl.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))

        content_lbl = QLabel(content)
        content_lbl.setStyleSheet("color: #666; font-size:9pt;")

        text_layout.addWidget(title_lbl)
        text_layout.addWidget(content_lbl)

        # 右侧箭头
        arrow_lbl = QLabel(">")
        arrow_lbl.setFont(QFont("Arial", 14))
        arrow_lbl.setStyleSheet("color: #888;")

        layout.addWidget(icon_lbl)
        layout.addLayout(text_layout)
        layout.addStretch()
        layout.addWidget(arrow_lbl)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(e)

# ===================== 功能页面 =====================
class HomePage(BasePage):
    def __init__(self, parent=None):
        super().__init__("Home.ui", parent)
        self.setObjectName("HomePageUI")
        self.update_text()

    def update_text(self):
        if not username or username.strip() == "":
            self.wellcome_label.setText("欢迎使用NEXT STATION，请先去设置页输入用户名。")
        else:
            self.wellcome_label.setText(f"欢迎使用NEXT STATION，尊敬的{username}。")

# ===================== 最终干净版 SettingsPage =====================
# ===================== 最终干净版 SettingsPage =====================
# ===================== 最终覆盖版 SettingsPage =====================
# ===================== 终极暴力显隐版 SettingsPage =====================
# ===================== 最终恢复UI版 SettingsPage =====================
# ===================== 最终恢复UI版 SettingsPage + 性能页下拉框 =====================
# ===================== 性能页：多选框版（自动同步时间 + 自动高性能） =====================
# ===================== 最终完整版 SettingsPage =====================
# ===================== 最终完整版 SettingsPage（全修复） =====================
class SettingsPage(BasePage):
    def __init__(self, parent=None):
        super().__init__("Settings_home.ui", parent)
        self.main_window = parent
        self.setObjectName("SettingsPageUI")

        

        from PyQt5.QtWidgets import QStackedWidget
        from qfluentwidgets import CheckBox

        self._lock = False

        self.overlay = QWidget(self)
        self.overlay.setGeometry(0, 0, self.width(), self.height())
        self.overlay.raise_()

        self.stacked = QStackedWidget(self.overlay)
        self.stacked.setGeometry(0, 0, self.width(), self.height())

        self.page_cards = QWidget()
        self.stacked.addWidget(self.page_cards)

        self.page1 = BasePage("Personalize.ui", self.stacked)
        self.page2 = BasePage("Performance.ui", self.stacked)
        self.page3 = BasePage("Security.ui", self.stacked)
        self.page4 = BasePage("Cloud.ui", self.stacked)
        self.page5 = BasePage("Help.ui", self.stacked)
        self.page6 = BasePage("AboutSub.ui", self.stacked)

        self.stacked.addWidget(self.page1)
        self.stacked.addWidget(self.page2)
        self.stacked.addWidget(self.page3)
        self.stacked.addWidget(self.page4)
        self.stacked.addWidget(self.page5)
        self.stacked.addWidget(self.page6)

        # 自动启动多选框
        self.cb_auto_mc = CheckBox("开机自动启动 Minecraft", self.page2)
        self.cb_auto_mc.setGeometry(90, 60, 280, 30)

        self.cb_auto_mini = CheckBox("开机自动启动 迷你世界", self.page2)
        self.cb_auto_mini.setGeometry(90, 100, 280, 30)

        self.cb_time = CheckBox("开机自动同步网络时间", self.page2)
        self.cb_time.setGeometry(90, 140, 280, 30)

        self.cb_power = CheckBox("开机自动启用高性能模式", self.page2)
        self.cb_power.setGeometry(90, 180, 280, 30)

        self.cb_auto_mc.setChecked(config_data.get("auto_start_mc", False))
        self.cb_auto_mini.setChecked(config_data.get("auto_start_mini", False))
        self.cb_time.setChecked(config_data.get("auto_sync_time", False))
        self.cb_power.setChecked(config_data.get("auto_high_performance", False))

        self.cb_auto_mc.clicked.connect(self.on_save_auto_options)
        self.cb_auto_mini.clicked.connect(self.on_save_auto_options)
        self.cb_time.clicked.connect(self.on_save_auto_options)
        self.cb_power.clicked.connect(self.on_save_auto_options)

        self.cb_time.setEnabled(ultimate_extras)
        self.cb_power.setEnabled(ultimate_extras)

        # 面包屑
        self.breadcrumb = BreadcrumbBar(self.overlay)
        self.breadcrumb.setGeometry(20, 18, 400, 36)
        self.breadcrumb.addItem("home", "设置主页")
        self.breadcrumb.raise_()
        self.breadcrumb.currentItemChanged.connect(self.on_breadcrumb_clicked)

        # 卡片
        card_w = 780
        card_h = 70
        space = 10

        self.card1 = Win11SettingCard(FIF.PALETTE, "个性化", "背景与主题色", self.page_cards)
        self.card1.setGeometry(20, 50, card_w, card_h)

        self.card2 = Win11SettingCard(FIF.SPEED_HIGH, "性能", "自动化配置", self.page_cards)
        self.card2.setGeometry(20, 50+card_h+space, card_w, card_h)

        self.card3 = Win11SettingCard(MyIcon.SHIELD, "账户与安全", "账户设置与密码保护", self.page_cards)
        self.card3.setGeometry(20, 50+(card_h+space)*2, card_w, card_h)

        self.card4 = Win11SettingCard(FIF.CLOUD, "云服务", "云端同步、在线账户与PLAY IN EVERYWHERE", self.page_cards)
        self.card4.setGeometry(20, 50+(card_h+space)*3, card_w, card_h)

        self.card5 = Win11SettingCard(FIF.HELP, "帮助", "使用说明", self.page_cards)
        self.card5.setGeometry(20, 50+(card_h+space)*4, card_w, card_h)

        self.card6 = Win11SettingCard(FIF.INFO, "关于", "版本信息", self.page_cards)
        self.card6.setGeometry(20, 50+(card_h+space)*5, card_w, card_h)

        self.card1.clicked.connect(lambda: self._goto(1, "个性化"))
        self.card2.clicked.connect(lambda: self._goto(2, "性能"))
        self.card3.clicked.connect(lambda: self._goto(3, "安全"))
        self.card4.clicked.connect(lambda: self._goto(4, "云服务"))
        self.card5.clicked.connect(lambda: self._goto(5, "帮助"))
        self.card6.clicked.connect(lambda: self._goto(6, "关于"))

        self.page1.choose_color.clicked.connect(self.open_fluent_color_dialog)
        self.page1.dark_mode_button = SwitchButton(self.page1)
        self.page1.dark_mode_button.setGeometry(100, 93, 90, 30)
        self.page1.dark_mode_button.setText("暗黑模式")
        self.page1.dark_mode_button.checkedChanged.connect(self.settheme)
        self.page1.theme_default.clicked.connect(self.main_window.set_background_default)
        self.page1.theme_minecraft.clicked.connect(self.main_window.set_background_minecraft)
        self.page1.theme_miniworld.clicked.connect(self.main_window.set_background_miniworld)
        self.page3.set_password_button.clicked.connect(self.set_password)
        self.page3.username_ok_bu.clicked.connect(self.get_input_value)
        self.page1.choose_color.clicked.connect(self.open_fluent_color_dialog)
        self.page4.server_cloud_combobox.addItems(["40分钟","20分钟","10分钟"])
        if not ultimate_extras:
            self.page4.server_cloud_combobox.setEnabled(False)
        else:
            self.page4.server_cloud_combobox.setEnabled(True)

    # 放在 SettingsPage 类里面任意位置
    def set_password(self):
        from qfluentwidgets import MessageBoxBase, SubtitleLabel

        class SetPasswordBox(MessageBoxBase):
            def __init__(self, parent=None):
                super().__init__(parent)
                self.setWindowTitle("设置管理密码")

                self.titleLabel = SubtitleLabel("请设置解锁密码", self)
                self.edit = LineEdit(self)
                self.edit.setPlaceholderText("输入密码")
                self.edit.setClearButtonEnabled(True)

                self.viewLayout.addWidget(self.titleLabel)
                self.viewLayout.addWidget(self.edit)

                self.yesButton.setText("确定")
                self.cancelButton.setText("取消")
                self.widget.setMinimumWidth(360)

            def get_text(self):
                return self.edit.text().strip()

        # ✅ 修复：必须传 self 当 parent
        box = SetPasswordBox(self)
        if box.exec():
            pwd = box.get_text()
            config_data["password"] = pwd
            save_config(config_data)
            InfoBar.success(
                "设置成功", 
                "密码已保存到 config.json", 
                parent=self.main_window, 
                position=InfoBarPosition.TOP
            )
                
        

    def on_save_auto_options(self):
        if not ultimate_extras:
            self.cb_time.setChecked(False)
            self.cb_power.setChecked(False)

        config_data["auto_start_mc"] = self.cb_auto_mc.isChecked()
        config_data["auto_start_mini"] = self.cb_auto_mini.isChecked()
        config_data["auto_sync_time"] = self.cb_time.isChecked()
        config_data["auto_high_performance"] = self.cb_power.isChecked()
        save_config(config_data)
        
        # ✅ 修复 InfoBar 不弹窗
        InfoBar.success("已保存", "开机自动任务已更新", parent=self.main_window, duration=1200, position=InfoBarPosition.TOP)

    def settheme(self, is_checked):
        setTheme(Theme.DARK if is_checked else Theme.LIGHT)

    def open_fluent_color_dialog(self):
        w = ColorDialog(QColor(0, 120, 212), "选择主题色", self, enableAlpha=False)
        w.colorChanged.connect(setThemeColor)
        w.exec()

    def get_input_value(self):
        global username, config_data
        username = self.page3.lineEdit.text().strip()
        config_data["username"] = username
        save_config(config_data)
        InfoBar.success("用户名已设置",f"用户名已设置为“{username}”",parent=self.main_window,duration=1500)

    def _goto(self, index, name):
        self._lock = True
        self.stacked.setCurrentIndex(index)
        self.breadcrumb.clear()
        self.breadcrumb.addItem("home", "主页")
        self.breadcrumb.addItem(name, name)
        self._lock = False

    def on_breadcrumb_clicked(self, index):
        if self._lock: return
        if index == "home":
            self.go_home()

    def go_home(self):
        self._lock = True
        self.stacked.setCurrentIndex(0)
        self.breadcrumb.clear()
        self.breadcrumb.addItem("home", "主页")
        self._lock = False

    def resizeEvent(self, event):
        super().resizeEvent(event)
        w, h = self.width(), self.height()
        self.overlay.setGeometry(0, 0, w, h)
        self.stacked.setGeometry(0, 0, w, h)


class AboutPage(BasePage):
    def __init__(self, parent=None):
        super().__init__("About.ui", parent)
        self.setObjectName("AboutPageUI")

class ManagePage(BasePage):
    def __init__(self, parent=None):
        super().__init__("Manage.ui", parent)
        self.main_window = parent
        self.setObjectName("ManagePageUI")
        self.minecraft_combobox.clear()
        self.minecraft_combobox.addItems(["无", "Basic 基础版", "Standard 标准版", "Pro 高级版","VIP","SVIP","XVIP","UVIP"])
        self.minecraft_combobox.setCurrentText(minecraft_pass if minecraft_pass else "无")
        self.minecraft_combobox.setEnabled(False)
        self.miniworld_combobox.addItems(["无","Basic 基础版","Basic 基础五次卡","Standard 标准版","Standard 标准五次卡","Pro 高级版","Pro 高级五次卡"])
        self.miniworld_combobox.setCurrentText(miniworld_pass if miniworld_pass else "无")
        self.miniworld_combobox.setEnabled(False)
        self.ultimate_switch = SwitchButton(self)
        self.ultimate_switch.setGeometry(450, 210, 130, 30)
        self.ultimate_switch.setText("终极系统特权")
        self.ultimate_switch.setChecked(ultimate_extras)
        self.ultimate_switch.setEnabled(False)
        self.admin_password_ok_bu.clicked.connect(self.login_admin)
        self.admin_password_off_bu.clicked.connect(self.unlogin_admin)
        self.minecraft_pass_ok_btu.clicked.connect(self.minecraft_pass_ok)
        self.miniworld_pass_ok_btu.clicked.connect(self.miniworld_pass_ok)
        self.auto_resource_btu.clicked.connect(self.auto_resource)
        self.ultimate_switch.checkedChanged.connect(self.on_ultimate_changed)

    def on_ultimate_changed(self, is_checked):
        global ultimate_extras, config_data
        if user != "admin":
            InfoBar.warning(
                title="警告",
                content="仅管理员可操作",
                parent=self,
                duration=2000,
                position=InfoBarPosition.TOP
            )
            self.ultimate_switch.setChecked(ultimate_extras)
            return
        ultimate_extras = is_checked
        config_data["ultimate_extras"] = ultimate_extras
        save_config(config_data)
        self.main_window.refresh_tools_permission()

        if not ultimate_extras:
            self.main_window.SettingsPage.page4.server_cloud_combobox.setEnabled(False)
        else:
            self.main_window.SettingsPage.page4.server_cloud_combobox.setEnabled(True)

        InfoBar.success(
            title="成功",
            content=f"终极特权已{'开启' if is_checked else '关闭'}",
            parent=self,
            duration=2000,
            position=InfoBarPosition.TOP
        )

    def auto_resource(self):
        global user
        if user != "admin":
            InfoBar.warning(title="警告", content="无权限", parent=self).show()
            return
        try:
            shutil.copytree(SOURCE_FILE, os.path.join(TARGET_PATH, os.path.basename(SOURCE_FILE)), dirs_exist_ok=True)
            InfoBar.success(title="成功", content="文件复制完成", parent=self).show()
        except:
            InfoBar.error(title="失败", content="复制出错", parent=self).show()

    def miniworld_pass_ok(self):
        global miniworld_pass, miniworld_activate_time, miniworld_expire_time, config_data
        if user != "admin": return
        s = self.miniworld_combobox.currentText()
        miniworld_pass = s
        now = get_now_timestamp()
        day = MINI_LICENSE_RULE.get(s,0)
        miniworld_activate_time = now
        miniworld_expire_time = now+day*86400
        config_data["miniworld_pass"]=s
        config_data["miniworld_activate_time"]=now
        config_data["miniworld_expire_time"]=now+day*86400
        save_config(config_data)
        InfoBar.success(title="完成", content=f"迷你世界{s}已激活，有效期{day}天", parent=self).show()

    def minecraft_pass_ok(self):
        global minecraft_pass, minecraft_activate_time, minecraft_expire_time, config_data
        if user != "admin": return
        s = self.minecraft_combobox.currentText()
        minecraft_pass = s
        now = get_now_timestamp()
        day = MC_LICENSE_RULE.get(s,0)
        minecraft_activate_time = now
        minecraft_expire_time = now+day*86400
        config_data["minecraft_pass"]=s
        config_data["minecraft_activate_time"]=now
        config_data["minecraft_expire_time"]=now+day*86400
        save_config(config_data)
        InfoBar.success(title="完成", content=f"Minecraft {s}已激活，有效期{day}天", parent=self).show()

    def login_admin(self):
        global user
        if self.PasswordLineEdit.text().strip() == "114514":  # 管理员密码，开源代码将使用伪密码，将此密码输入至发行版无法使用。
            user = "admin"
            self.minecraft_combobox.setEnabled(True)
            self.miniworld_combobox.setEnabled(True)
            self.ultimate_switch.setEnabled(True)
            InfoBar.success(title="成功", content="管理员已登录", parent=self).show()
        else:
            InfoBar.error(title="错误", content="密码错误", parent=self).show()

    def unlogin_admin(self):
        global user
        user = "user"
        self.minecraft_combobox.setEnabled(False)
        self.miniworld_combobox.setEnabled(False)
        self.ultimate_switch.setEnabled(False)
        InfoBar.info(title="提示", content="已退出管理员", parent=self).show()

class PassPage(BasePage):
    def __init__(self, parent=None):
        super().__init__("Pass.ui", parent)
        self.setObjectName("PassPageUI")
        self.pass_label.setText(f"Minecraft {minecraft_pass}\n迷你世界 {miniworld_pass}")

class GamePage(BasePage):
    def __init__(self, parent=None):
        super().__init__("Game.ui", parent)
        self.setObjectName("GamePageUI")
        self.minecraft_btu.clicked.connect(self.open_minecraft)
        self.miniworld_btu.clicked.connect(self.open_miniworld)
        self.load_game_icons()

    def load_game_icons(self):
        mc_icon_path = os.path.join(ICON_ROOT, "Minecraft_LOGO.webp")
        mini_icon_path = os.path.join(ICON_ROOT, "MiniWorld_LOGO.png")
        if os.path.exists(mc_icon_path):
            self.minecraft_btu.setIcon(QIcon(mc_icon_path))
            self.minecraft_btu.setIconSize(QSize(112, 112))
        if os.path.exists(mini_icon_path):
            self.miniworld_btu.setIcon(QIcon(mini_icon_path))
            self.miniworld_btu.setIconSize(QSize(112, 112))
        

    def open_minecraft(self):
        mc_expired,_ = check_license_expire()
        if mc_expired or minecraft_pass=="无":
            InfoBar.error(title="错误", content="许可证无效或已到期", parent=self).show()
            return
        try:
            p = os.path.join(BASE_DIR,"NEXT STUDIOS","Program Files","NEXT STATION","Resource Files","Games","Minecraft","Plain Craft Launcher 2.exe")
            if os.path.exists(p):
                os.startfile(p)
                InfoBar.success(title="成功", content="启动我的世界", parent=self).show()
        except:
            try:
                p = os.path.join(BASE_DIR,"NEXT STUDIOS","Program Files","NEXT STATION","Resource Files","Games","Minecraft","PCL.exe")
                if os.path.exists(p):
                    os.startfile(p)
                    InfoBar.success(title="成功", content="启动我的世界", parent=self).show()
            except:
                try:
                    p = os.path.join(BASE_DIR,"NEXT STUDIOS","Program Files","NEXT STATION","Resource Files","Games","Minecraft","Plain Craft Launcher 2 - 副本.exe")
                    if os.path.exists(p):
                        os.startfile(p)
                        InfoBar.success(title="成功", content="启动我的世界", parent=self).show()
                except:
                    InfoBar.error(title="错误", content="启动失败", parent=self).show()

    def open_miniworld(self):
        _, mini_expired = check_license_expire()
        if mini_expired or miniworld_pass == "无":
            InfoBar.error(title="错误", content="许可证无效或已到期", parent=self).show()
            return
        
        if not os.path.exists(MINIWORLD_EXE_PATH):
            if os.path.exists(MINIWORLD_INSTALLER_PATH):
                InfoBar.info(
                    title="提示",
                    content="未检测到迷你世界本体，请联系支持人员，正在启动安装程序...",
                    parent=self,
                    duration=2000,
                    position=InfoBarPosition.TOP
                )
                try:
                    os.startfile(MINIWORLD_INSTALLER_PATH)
                except:
                    InfoBar.error(title="错误", content="安装程序启动失败", parent=self).show()
            else:
                InfoBar.error(title="错误", content="未检测到迷你世界本体和安装程序", parent=self).show()
            return
        
        try:
            os.startfile(MINIWORLD_EXE_PATH)
            InfoBar.success(title="成功", content="启动迷你世界", parent=self).show()
        except:
            InfoBar.error(title="错误", content="启动失败", parent=self).show()

class ToolsPage(BasePage):
    def __init__(self, parent=None):
        super().__init__("Tools.ui", parent)
        self.setObjectName("ToolsPageUI")
        self.minecraft_connect_ready_btu.clicked.connect(self.open_mc_port)
        self.my_ip_btu.clicked.connect(self.get_ipv4)
        self.kill_jiyu_btu.clicked.connect(self.kill_jiyu)
        self.high_performance.clicked.connect(self.set_power_plan_high_performance)
        self.time_sync.clicked.connect(self.sync_network_time)
        self.update_tools_permission()
    
    def set_jiyu_channel(channel=32):
        """
        修改极域电子教室学生端频道
        默认改为 32（自由模式，不拦截程序）
        """
        # 极域注册表固定路径
        reg_path = r"SOFTWARE\TopDomain\e-Learning Class Standard\1.00"
        
        try:
            # 打开注册表项（需要管理员权限）
            key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                reg_path,
                0,
                winreg.KEY_SET_VALUE | winreg.KEY_READ
            )
            
            # 修改 ChannelId = 32
            winreg.SetValueEx(key, "ChannelId", 0, winreg.REG_DWORD, channel)
            winreg.CloseKey(key)
            print(f"✅ 极域频道已成功修改为：{channel}")
            
        except PermissionError:
            print("❌ 权限不足！请【右键→以管理员身份运行】此脚本")
        except FileNotFoundError:
            print("❌ 未找到极域注册表，可能安装路径不同")
        except Exception as e:
            print(f"❌ 修改失败：{e}")

    def restart_jiyu_student():
        """结束并重新启动极域学生端，使频道生效"""
        print("\n🔄 正在重启极域学生端...")
        
        # 1. 结束进程
        try:
            subprocess.run(
                ["taskkill", "/f", "/im", "StudentMain.exe"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            time.sleep(1)
        except:
            pass
        
        # 2. 启动学生端（默认路径）
        paths = [
            r"C:\Program Files\TopDomain\e-Learning Class\StudentMain.exe",
            r"C:\Program Files (x86)\TopDomain\e-Learning Class\StudentMain.exe"
        ]
        
        for p in paths:
            if os.path.exists(p):
                subprocess.Popen(p)
                print("✅ 极域学生端已重启，频道 32 已生效！")
                return
        
        print("⚠️ 未找到学生端程序，请手动运行")

    def sync_network_time(self):
        if not ultimate_extras:
            InfoBar.warning("权限不足", "仅终极特权可使用此功能", parent=self, duration=2000)
            return

        try:
            # 必须加管理员权限才能同步时间
            subprocess.run(
                ["w32tm", "/resync"],
                shell=True,
                check=True,
                creationflags=0x08000000
            )
            InfoBar.success("成功", "系统时间已同步！", parent=self, duration=2000)
        except subprocess.CalledProcessError:
            InfoBar.error("失败", "请**以管理员身份运行软件**再试", parent=self, duration=3000)
        except:
            InfoBar.error("失败", "时间同步失败", parent=self, duration=2000)

    # ===================== 【修复】高性能模式（正确命令）
    def set_power_plan_high_performance(self):
        if not ultimate_extras:
            InfoBar.warning("权限不足", "仅终极特权可使用此功能", parent=self, duration=2000)
            return

        try:
            subprocess.run(
                "powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c",
                shell=True,
                creationflags=0x08000000
            )
            InfoBar.success("成功", "已切换到【高性能模式】", parent=self, duration=2000)
        except:
            InfoBar.error("失败", "请以管理员身份运行", parent=self, duration=2000)

    def update_tools_permission(self):
        allow = minecraft_pass in {"SVIP","XVIP","UVIP"}
        self.minecraft_connect_ready_btu.setEnabled(allow)
        self.my_ip_btu.setEnabled(allow)
        self.kill_jiyu_btu.setEnabled(allow)
        self.time_sync.setEnabled(ultimate_extras)
        self.high_performance.setEnabled(ultimate_extras)

    def kill_jiyu(self):
        kill_process_fast(["studentmain.exe"])
        InfoBar.success(title="成功", content="已关闭极域", parent=self).show()

    def open_mc_port(self):
        try:
            subprocess.run("netsh advfirewall firewall add rule name=MC25565 dir=in action=allow protocol=TCP localport=25565", shell=True, creationflags=0x08000000)
            InfoBar.success(title="成功", content="端口已放行", parent=self).show()
        except:
            InfoBar.error(title="失败", content="端口配置失败", parent=self).show()

    def get_ipv4(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 8))
            ip = s.getsockname()[0]
            s.close()
            MessageBox("本机IP", ip, self).exec()
        except:
            MessageBox("错误", "获取失败", self).exec()

class HelpPage(BasePage):
    def __init__(self, parent=None):
        super().__init__("Help.ui", parent)
        self.setObjectName("HelpPageUI")

class ModsPage(BasePage):
    def __init__(self, parent=None):
        super().__init__("Mods.ui", parent)
        self.setObjectName("ModsUI")

class QuicklyStartPage(BasePage):
    def __init__(self, parent=None):
        super().__init__("QuickStart.ui", parent)
        self.setObjectName("QuickStartUI")

class NewPage(BasePage):
    def __init__(self, parent=None):
        super().__init__("New.ui", parent)
        self.setObjectName("NewUI")

# ===================== 主窗口 =====================
# ===================== 主窗口（全修复版） =====================
class MainWindow(FluentWindow):
    def __init__(self):
        super().__init__()
        self.resize(930, 650)
        self.setWindowTitle("NEXT STATION")
        setThemeColor(QColor(0, 120, 212))
        setTheme(Theme.LIGHT)

        self.setWindowIcon(FIF.GAME.icon())
        
        self.bg_label = QLabel(self)
        self.bg_label.setGeometry(0, 0, self.width(), self.height())
        self.bg_label.setScaledContents(True)
        self.bg_label.lower()
        
        self.splashScreen = SplashScreen(self.windowIcon(), self)
        self.splashScreen.setIconSize(QSize(150, 150))
        self.splashScreen.setWindowFlags(self.splashScreen.windowFlags() | Qt.WindowStaysOnTopHint)
        self.show()
        self.splashScreen.show()
        QApplication.processEvents()

        self.ui_initialized = False

        # 修复：定时器延迟调用
        QTimer.singleShot(100, self._delayed_init)

        # 许可证检查
        self.license_timer = QTimer(self)
        self.license_timer.setTimerType(Qt.PreciseTimer)
        self.license_timer.timeout.connect(self.auto_check_license)

    # 修复：延迟初始化
    def _delayed_init(self):
        self.lite_clean_process(password)
        QTimer.singleShot(200, self.init_ui)

    def lite_clean_process(self,password):
        kill_minecraft_process()
        kill_miniworld_process()
        check_license_expire()

        password = config_data.get("password")

        if password == None:
            InfoBar.warning("未设置密码", "建议您设置密码以保护您的NEXT STATION游戏", parent=self, duration=2500)
            
        

    def auto_check_license(self):
        mc_expired, mini_expired = check_license_expire()
        if mc_expired:
            InfoBar.error("许可证到期", "Minecraft 已过期", parent=self, duration=3000)
        if mini_expired:
            InfoBar.error("许可证到期", "迷你世界已过期", parent=self, duration=3000)

    def init_ui(self):
        self.HomePage = HomePage(self)
        self.SettingsPage = SettingsPage(self)
        self.AboutPage = AboutPage(self)
        self.ManagePage = ManagePage(self)
        self.PassPage = PassPage(self)
        self.GamePage = GamePage(self)
        self.ToolsPage = ToolsPage(self)
        self.HelpPage = HelpPage(self)
        self.ModsPage = ModsPage(self)
        self.QuicklyStartPage = QuicklyStartPage(self)
        self.NewPage = NewPage(self)

        self.addSubInterface(self.HomePage, FIF.HOME, "主页", NavigationItemPosition.TOP)
        self.addSubInterface(self.GamePage, FIF.GAME, "游戏", NavigationItemPosition.TOP)
        self.addSubInterface(self.ToolsPage, FIF.DEVELOPER_TOOLS, "工具", NavigationItemPosition.TOP)
        self.addSubInterface(self.ModsPage, FIF.TILES, "模组", NavigationItemPosition.TOP)
        self.addSubInterface(self.PassPage, FIF.CERTIFICATE, "许可证", NavigationItemPosition.TOP)
        self.addSubInterface(self.ManagePage, SingleIcon.MY_ICON, "管理", NavigationItemPosition.TOP)
        self.addSubInterface(self.SettingsPage, FIF.SETTING, "设置", NavigationItemPosition.BOTTOM)
        self.addSubInterface(self.QuicklyStartPage, FIF.SPEED_HIGH, "快速启动", NavigationItemPosition.TOP)
        self.addSubInterface(self.NewPage, FIF.MEGAPHONE, "新增内容", NavigationItemPosition.BOTTOM)
        
        self.ui_initialized = True
        self.splashScreen.finish()

        # ✅ 自动启动（你之前忘加的）
        self.run_ultimate_auto_tasks()

    # ✅ 自动启动全套逻辑（修复 + 可用）
    def run_ultimate_auto_tasks(self):
        if config_data.get("auto_start_mc"):
            if minecraft_pass != "无":
                QTimer.singleShot(1000, self.GamePage.open_minecraft)
            else:
                InfoBar.error("启动失败", "Minecraft 许可证无效", self)

        if config_data.get("auto_start_mini"):
            if miniworld_pass != "无":
                QTimer.singleShot(1500, self.GamePage.open_miniworld)
            else:
                InfoBar.error("启动失败", "迷你世界许可证无效", self)

        # ===================== 修复：自动同步时间
        if ultimate_extras and config_data.get("auto_sync_time"):
            QTimer.singleShot(2000, self.ToolsPage.sync_network_time)

        # ===================== 修复：自动高性能
        if ultimate_extras and config_data.get("auto_high_performance"):
            QTimer.singleShot(2500, self.ToolsPage.set_power_plan_high_performance)

    def refresh_tools_permission(self):
        if hasattr(self, "ToolsPage"):
            self.ToolsPage.update_tools_permission()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.bg_label.setGeometry(0, 0, self.width(), self.height())

    def set_background_default(self):
        self.bg_label.clear()

    def set_background_minecraft(self):
        path = os.path.join(BASE_DIR, "mc_bg.png")
        if os.path.exists(path):
            self.bg_label.setPixmap(QPixmap(path))

    def set_background_miniworld(self):
        path = os.path.join(BASE_DIR, "mini_bg.jpg")
        if os.path.exists(path):
            self.bg_label.setPixmap(QPixmap(path))

# ===================== 程序入口 =====================
# ===================== 程序入口 =====================
if __name__ == '__main__':
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    
    
    app = QApplication(sys.argv)
    app.setWindowIcon(FIF.HOME.icon())

    try:
        # 1. 创建主窗口（会自动显示 splashScreen）
        window = MainWindow()
        

        # 2. 等待初始化完成 + 关闭启动屏
        QTimer.singleShot(300, lambda: window.splashScreen.finish())

        # 3. 延迟弹出密码框（等 splash 消失、主窗口准备好）
        def check_password_after_splash():
            password = config_data.get("password")
            if password is not None and password.strip() != "":
                from qfluentwidgets import MessageBoxBase, SubtitleLabel

                class LoginPwdBox(MessageBoxBase):
                    def __init__(self, parent=None):
                        super().__init__(parent)
                        self.setWindowTitle("验证密码")
                        self.titleLabel = SubtitleLabel("请输入密码解锁 NEXT STATION", self)
                        self.edit_password = PasswordLineEdit(self)
                        self.edit_password.setPlaceholderText("请输入密码")
                        self.edit_password.setClearButtonEnabled(True)

                        self.viewLayout.addWidget(self.titleLabel)
                        self.viewLayout.addWidget(self.edit_password)
                        self.yesButton.setText("确定")
                        self.cancelButton.setText("退出")
                        self.widget.setMinimumWidth(380)

                    def get_pwd(self):
                        return self.edit_password.text().strip()

                # 弹出密码框（父窗口 = 主窗口）
                box = LoginPwdBox(window)
                if not box.exec():
                    sys.exit()

                if box.get_pwd() != password:
                    MessageBox("错误", "密码不正确！", window).exec()
                    sys.exit()

            # 密码正确 → 显示主窗口
            window.show()
            InfoBar.success("登录成功", "密码验证通过", parent=window, position=InfoBarPosition.BOTTOM,duration=2000)

        # 延迟执行，确保 splashScreen 走完
        QTimer.singleShot(1100, check_password_after_splash)

        sys.exit(app.exec_())

    except Exception as e:
        MessageBox.critical("启动失败", f"错误：{str(e)}", parent=None).exec()
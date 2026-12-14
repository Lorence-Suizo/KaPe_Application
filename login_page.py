from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QLabel, QLineEdit, QMessageBox, QWidget


from accounts import password_checks
from database import DatabaseError
from ui import RULE_BAD, RULE_GOOD, label, make_button, put


# PASSWORD REQUIREMENT CHECKLIST
class Checklist:
    """Password requirement list that turns each rule green or red."""
    # INITIALIZE CHECKLIST
    def __init__(self, parent, x, y, count):
        self.title = label(parent, "Password must have:", x, y, 280, 20, "ruletitle")
        self.rows = [label(parent, "", x, y + 24 + 22 * i, 280, 20, "rule")
                     for i in range(count)]

    # GET ALL CHECKLIST WIDGETS
    def widgets(self):
        return [self.title] + self.rows

    # DISPLAY PASSWORD REQUIREMENT RESULTS
    def show(self, checks):
        for row, (text, ok) in zip(self.rows, checks):
            row.setText(("✓ " if ok else "✗ ") + text)
            row.setStyleSheet("color: " + (RULE_GOOD if ok else RULE_BAD) + ";")


# LOGIN AND REGISTRATION PAGE
class LoginPage(QWidget):
    """Login, registration and password reset screen shown before the app opens."""
    # INITIALIZE LOGIN PAGE
    def __init__(self, main):
        super().__init__()
        self.main = main
        self.password_rows = []
        self.setObjectName("gate")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFixedSize(1000, 720)

        # BUILD EACH VIEW OF THE PAGE, THEN CONNECT ITS BUTTONS AND FIELDS
        self.build_header()
        self.build_login_view()
        self.build_register_view()
        self.build_reset_view()
        self.connect_signals()

        # INITIALIZE PASSWORD RULE CHECKLISTS
        self.update_register_rules()
        self.update_reset_rules()

        # DISPLAY LOGIN VIEW BY DEFAULT
        self.show_view("login")

    # DISPLAY APPLICATION LOGO, NAME AND TAGLINE
    def build_header(self):
        # DISPLAY APPLICATION LOGO
        badge = label(self, "", 455, 36, 90, 90, "badge")
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon = QPixmap("assets/kape_icon.png")
        badge.setPixmap(icon.scaled(90, 90,
                                    Qt.AspectRatioMode.KeepAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation))

        # DISPLAY APPLICATION NAME AND TAGLINE
        for text, y, h, name in (
            ("KaPe", 134, 44, "brand"),
            ("Fresh coffee, ordered your way.", 180, 22, "tagline")
        ):
            label(self, text, 0, y, 1000, h, name).setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

    # CREATE LOGIN FORM AND STORE ITS WIDGETS
    def build_login_view(self):
        # CREATE LOGIN FORM
        self.lbl_login_title = label(self, "Welcome Back", 0, 232, 1000, 30, "heading")
        self.lbl_login_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_login_sub = label(self, "Log in to order and manage your orders.", 0, 264,
                                   1000, 20, "subheading")
        self.lbl_login_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.txt_login_user = put(QLineEdit(), self, 320, 306, 360, 42)
        self.txt_login_user.setPlaceholderText("Username")
        self.txt_login_pass, self.btn_eye_login = self.password_row(360, "Password", 42)
        self.btn_forgot = put(make_button("Forgot Password?", "linkright"), self, 520, 404, 160, 20)
        self.btn_login = put(make_button("Log in", "accent"), self, 320, 432, 360, 46)
        self.line_left = put(QLabel(""), self, 320, 504, 150, 1)
        self.line_left.setObjectName("line")
        self.lbl_or = label(self, "OR", 470, 494, 60, 20, "or")
        self.lbl_or.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.line_right = put(QLabel(""), self, 530, 504, 150, 1)
        self.line_right.setObjectName("line")
        self.btn_guest = put(make_button("Continue as Guest", "outline"), self, 320, 526, 360, 46)
        self.lbl_no_account = label(self, "Don't have an account?", 320, 594, 200, 28, "small")
        self.lbl_no_account.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.btn_to_register = put(make_button("Sign Up", "link"), self, 528, 594, 100, 28)

        # STORE LOGIN FORM WIDGETS
        self.login_items = [self.lbl_login_title, self.lbl_login_sub, self.txt_login_user,
                            self.txt_login_pass, self.btn_eye_login, self.btn_forgot,
                            self.btn_login, self.line_left, self.lbl_or, self.line_right,
                            self.btn_guest, self.lbl_no_account, self.btn_to_register]

    # CREATE REGISTRATION FORM AND STORE ITS WIDGETS
    def build_register_view(self):
        # CREATE REGISTRATION FORM
        self.lbl_reg_title = label(self, "Create Account", 0, 232, 1000, 30, "heading")
        self.lbl_reg_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_reg_sub = label(self, "Create your KaPe account to manage your orders.", 0, 264,
                                 1000, 20, "subheading")
        self.lbl_reg_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.txt_reg_user = put(QLineEdit(), self, 320, 298, 360, 40)
        self.txt_reg_user.setPlaceholderText("Username (3 to 20 letters, digits or _)")
        self.txt_reg_pass, self.btn_eye_reg = self.password_row(346, "Password")
        self.txt_reg_confirm, self.btn_eye_reg_confirm = self.password_row(394, "Confirm password")
        self.txt_reg_name = put(QLineEdit(), self, 320, 442, 360, 40)
        self.txt_reg_name.setPlaceholderText("Full name")
        self.txt_reg_contact = put(QLineEdit(), self, 320, 490, 360, 40)
        self.txt_reg_contact.setPlaceholderText("Contact number")
        self.txt_reg_address = put(QLineEdit(), self, 320, 538, 360, 40)
        self.txt_reg_address.setPlaceholderText("Address (optional)")
        self.btn_register = put(make_button("Register", "accent"), self, 320, 588, 360, 44)
        self.lbl_have_account = label(self, "Already have an account?", 320, 640, 200, 28, "small")
        self.lbl_have_account.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.btn_to_login = put(make_button("Log in", "link"), self, 528, 640, 100, 28)
        self.register_rules = Checklist(self, 700, 298, 8)

        # STORE REGISTRATION FORM WIDGETS
        self.register_items = [self.lbl_reg_title, self.lbl_reg_sub, self.txt_reg_user,
                               self.txt_reg_pass, self.btn_eye_reg, self.txt_reg_confirm,
                               self.btn_eye_reg_confirm, self.txt_reg_name,
                               self.txt_reg_contact, self.txt_reg_address, self.btn_register,
                               self.lbl_have_account, self.btn_to_login
                               ] + self.register_rules.widgets()

    # CREATE PASSWORD RESET FORM AND STORE ITS WIDGETS
    def build_reset_view(self):
        # CREATE PASSWORD RESET FORM
        self.lbl_reset_title = label(self, "Reset Password", 0, 232, 1000, 30, "heading")
        self.lbl_reset_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_reset_sub = label(self, "Enter your username and the contact number on your account.",
                                   0, 264, 1000, 20, "subheading")
        self.lbl_reset_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.txt_reset_user = put(QLineEdit(), self, 320, 298, 360, 40)
        self.txt_reset_user.setPlaceholderText("Username")
        self.txt_reset_contact = put(QLineEdit(), self, 320, 346, 360, 40)
        self.txt_reset_contact.setPlaceholderText("Contact number on your account")
        self.txt_reset_pass, self.btn_eye_reset = self.password_row(394, "New password")
        self.txt_reset_confirm, self.btn_eye_reset_confirm = self.password_row(442, "Confirm new password")
        self.btn_reset = put(make_button("Reset Password", "accent"), self, 320, 498, 360, 46)
        self.btn_reset_back = put(make_button("Back to Log in", "link"), self, 400, 556, 200, 28)
        self.reset_rules = Checklist(self, 700, 298, 8)

        # STORE PASSWORD RESET FORM WIDGETS
        self.reset_items = [self.lbl_reset_title, self.lbl_reset_sub, self.txt_reset_user,
                            self.txt_reset_contact, self.txt_reset_pass, self.btn_eye_reset,
                            self.txt_reset_confirm, self.btn_eye_reset_confirm, self.btn_reset,
                            self.btn_reset_back] + self.reset_rules.widgets()

    # CONNECT BUTTONS AND INPUT FIELDS TO THEIR FUNCTIONS
    def connect_signals(self):
        # CONNECT LOGIN PAGE NAVIGATION BUTTONS
        self.btn_to_register.clicked.connect(self.open_register)
        self.btn_to_login.clicked.connect(self.open_login)
        self.btn_forgot.clicked.connect(self.open_reset)
        self.btn_reset_back.clicked.connect(self.open_login)

        # CONNECT LOGIN AND REGISTRATION ACTIONS
        self.btn_guest.clicked.connect(self.guest)
        self.btn_login.clicked.connect(self.login)
        self.txt_login_pass.returnPressed.connect(self.login)
        self.btn_register.clicked.connect(self.register)
        self.btn_reset.clicked.connect(self.reset_password)

        # UPDATE PASSWORD RULES WHEN INPUT CHANGES
        for field in (self.txt_reg_user, self.txt_reg_pass, self.txt_reg_confirm):
            field.textChanged.connect(self.update_register_rules)

        for field in (self.txt_reset_user, self.txt_reset_pass, self.txt_reset_confirm):
            field.textChanged.connect(self.update_reset_rules)

    # CREATE PASSWORD INPUT FIELD WITH SHOW/HIDE BUTTON
    def password_row(self, y, placeholder, height=40):
        field = put(QLineEdit(), self, 320, y, 290, height)
        field.setPlaceholderText(placeholder)
        field.setEchoMode(QLineEdit.EchoMode.Password)
        eye = put(make_button("Show", "eye"), self, 620, y + (height - 30) // 2, 60, 30)

        # TOGGLE PASSWORD VISIBILITY WHEN BUTTON IS CLICKED
        def toggle_visibility(checked=False):
            self.toggle_password(field, eye)

        eye.clicked.connect(toggle_visibility)

        # STORE PASSWORD FIELD AND BUTTON FOR RESETTING
        self.password_rows.append((field, eye))
        return field, eye

    # TOGGLE PASSWORD VISIBILITY
    def toggle_password(self, field, button):
        if button.text() == "Show":
            field.setEchoMode(QLineEdit.EchoMode.Normal)
            button.setText("Hide")
        else:
            field.setEchoMode(QLineEdit.EchoMode.Password)
            button.setText("Show")

    # CHECK A PASSWORD AGAINST THE RULES, SHOW THE CHECKLIST AND ENABLE THE BUTTON ONLY WHEN ALL PASS
    def refresh_rules(self, user_field, password_field, confirm_field, rules, button):
        password = password_field.text()
        checks = password_checks(password, user_field.text().strip())
        checks.append(("Both passwords match",
                       password != "" and password == confirm_field.text()))
        rules.show(checks)
        button.setEnabled(all(ok for _text, ok in checks))

    # UPDATE REGISTRATION PASSWORD REQUIREMENTS
    def update_register_rules(self, *_):
        self.refresh_rules(self.txt_reg_user, self.txt_reg_pass, self.txt_reg_confirm,
                           self.register_rules, self.btn_register)

    # UPDATE PASSWORD RESET REQUIREMENTS
    def update_reset_rules(self, *_):
        self.refresh_rules(self.txt_reset_user, self.txt_reset_pass, self.txt_reset_confirm,
                           self.reset_rules, self.btn_reset)

    # DISPLAY SELECTED LOGIN PAGE VIEW
    def show_view(self, name):
        views = {"login": self.login_items, "register": self.register_items,
                 "reset": self.reset_items}
        for key, widgets in views.items():
            for widget in widgets:
                widget.setVisible(key == name)
        focus = {"login": self.txt_login_user, "register": self.txt_reg_user,
                 "reset": self.txt_reset_user}
        focus[name].setFocus()

    # OPEN REGISTRATION VIEW
    def open_register(self, checked=False):
        self.show_view("register")

    # OPEN LOGIN VIEW
    def open_login(self, checked=False):
        self.show_view("login")

    # OPEN PASSWORD RESET VIEW
    def open_reset(self, checked=False):
        self.show_view("reset")

    # RESET PASSWORD FIELDS AND DISPLAY LOGIN VIEW
    def reset(self):
        for field, eye in self.password_rows:
            field.setText("")
            field.setEchoMode(QLineEdit.EchoMode.Password)
            eye.setText("Show")
        self.show_view("login")

    # CONTINUE AS GUEST
    def guest(self):
        self.main.enter_app(None)

    # LOG IN USER
    def login(self):
        try:
            user = self.main.account_service.login(self.txt_login_user.text(),
                                                   self.txt_login_pass.text())
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))
            return
        self.txt_login_user.setText("")
        self.txt_login_pass.setText("")
        self.main.enter_app(user)

    # REGISTER NEW ACCOUNT
    def register(self):
        try:
            user = self.main.account_service.register(
                self.txt_reg_user.text(), self.txt_reg_pass.text(), self.txt_reg_confirm.text(),
                self.txt_reg_name.text(), self.txt_reg_contact.text(), self.txt_reg_address.text())
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))
            return
        for field in (self.txt_reg_user, self.txt_reg_pass, self.txt_reg_confirm,
                      self.txt_reg_name, self.txt_reg_contact, self.txt_reg_address):
            field.setText("")
        self.show_view("login")
        self.txt_login_user.setText(user.username)
        self.txt_login_pass.setFocus()
        QMessageBox.information(self, "KaPe", "Account created. Log in with your new username.")

    # RESET USER PASSWORD
    def reset_password(self):
        try:
            user = self.main.account_service.reset_password(
                self.txt_reset_user.text(), self.txt_reset_contact.text(),
                self.txt_reset_pass.text(), self.txt_reset_confirm.text())
        except (ValueError, DatabaseError) as error:
            QMessageBox.warning(self, "KaPe", str(error))
            return
        for field in (self.txt_reset_user, self.txt_reset_contact, self.txt_reset_pass,
                      self.txt_reset_confirm):
            field.setText("")
        self.show_view("login")
        self.txt_login_user.setText(user.username)
        self.txt_login_pass.setFocus()
        QMessageBox.information(self, "KaPe", "Password changed. Log in with your new password.")
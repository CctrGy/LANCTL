"""Presentation rows for the remote-users modal."""


def remote_users_rows(users, *, get_t):
    rows = [
        f"{user['username']:<24} {','.join(user.get('roles', [])):<18} "
        f"{'ACTIVO' if user.get('enabled') else 'DESACTIVADO':<12} "
        f"{'CONFIGURADA' if user.get('passwordConfigured') else 'CLAVE/OTRO'}"
        for user in users
    ]
    if not rows:
        rows = [get_t()("LANCTL.UI.SCREEN.NO_REMOTE_USERS_PRESS_N_TO_CREATE_THE_FIRST_ONE")]
    return rows

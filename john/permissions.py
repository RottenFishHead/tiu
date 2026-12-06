def is_john_admin(user):
    return (
        user.is_authenticated
        and user.is_staff
        and user.get_username() != "Uschi"
    )

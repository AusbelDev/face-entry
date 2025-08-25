def open_door(seconds: float = 3.0):
    print(f"[RELAY] Open door for {seconds}s")

    def buzz_error(seconds: float = 1.0):
        print(f"[RELAY] Buzz error for {seconds}s")

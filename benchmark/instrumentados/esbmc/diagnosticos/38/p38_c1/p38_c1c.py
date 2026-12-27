def verificar_p38(corrente: float) -> None:
    if 1.0 <= corrente <= 30.0:
        delta = corrente * 1.0 / 60.0 * 100.0
        assert delta > 0.0

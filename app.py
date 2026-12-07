"""Frontend de EduSO AI.

La navegación, los temas y el tutor siguen en esta aplicación. Las pantallas de
procesos, memoria, terminal y retos leen ``listar_modulos()``: si ``listo`` es
falso se muestran como «En desarrollo» y no simulan un resultado.
"""

from __future__ import annotations

import streamlit as st

from src.navegacion import VISTAS, buscar_modulo, etiqueta_estado, modulos, vista_de_modulo
from src.preprocess import normalizar_texto
from src.services.tutor import PreguntaInvalidaError, ServicioTutor


st.set_page_config(page_title="EduSO AI", page_icon="🧠", layout="wide")

TEMAS = ["procesos", "memoria", "kernel", "comandos", "archivos"]
TITULOS_TEMA = {
    "procesos": "Procesos",
    "memoria": "Memoria RAM",
    "kernel": "Kernel",
    "comandos": "Comandos Linux",
    "archivos": "Archivos y carpetas",
}
DESCRIPCIONES_TEMA = {
    "procesos": "Descubre qué ocurre cuando abres una aplicación.",
    "memoria": "Aprende cómo se usa y se libera la RAM.",
    "kernel": "Conoce quién coordina el hardware y los programas.",
    "comandos": "Practica instrucciones básicas de la terminal.",
    "archivos": "Aprende a organizar archivos y carpetas.",
}
PREGUNTAS_EJEMPLO = {
    "procesos": "¿Qué es un proceso?",
    "memoria": "¿Para qué sirve la memoria RAM?",
    "kernel": "¿Qué hace el kernel?",
    "comandos": "¿Qué hace el comando pwd?",
    "archivos": "¿Cómo creo una carpeta en Linux?",
}


def aplicar_estilo() -> None:
    st.markdown(
        """
        <style>
        .block-container { padding-top: 1.4rem; max-width: 1080px; }
        [data-testid="stSidebar"] { border-right: 1px solid rgba(28, 36, 48, 0.08); }
        @media (max-width: 760px) {
            [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: 0.6rem; }
            [data-testid="stColumn"], [data-testid="column"] {
                width: 100% !important;
                flex: 1 1 100% !important;
                min-width: 100% !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource
def obtener_tutor() -> ServicioTutor:
    return ServicioTutor()


def abrir_tema(tema: str) -> None:
    st.session_state["selector_tema"] = tema
    st.session_state["tema_seleccionado"] = tema
    st.session_state["navegacion"] = "Explorar temas"


def preguntar_sobre_tema(tema: str) -> None:
    st.session_state["tema_seleccionado"] = tema
    st.session_state["selector_tema"] = tema
    st.session_state["pregunta_tutor"] = PREGUNTAS_EJEMPLO[tema]
    st.session_state["navegacion"] = "Tutor IA"


def abrir_modulo(clave: str) -> None:
    vista = vista_de_modulo(clave)
    if vista:
        st.session_state["navegacion"] = vista


def obtener_tutor_contenido(tema: str):
    from src.knowledge_base import obtener_contenido

    contenido = obtener_contenido(tema)
    if contenido is None:
        raise ValueError(f"No hay contenido educativo registrado para: {tema}")
    return contenido


def mostrar_en_desarrollo(clave: str) -> None:
    modulo = buscar_modulo(clave) or {
        "titulo": clave,
        "resumen": "Este laboratorio todavía no tiene una implementación.",
        "responsable": "equipo",
    }
    st.title(str(modulo["titulo"]))
    st.warning("En desarrollo")
    st.write(str(modulo["resumen"]))
    st.caption(f"Responsable: {modulo['responsable']}")
    st.info(
        "La pantalla se habilita cuando el catálogo marca el módulo como listo. "
        "Mientras tanto no hay una simulación provisional."
    )


def mostrar_inicio() -> None:
    st.title("¿Qué te gustaría entender hoy?")
    st.write(
        "Aprende Sistemas Operativos a tu ritmo. Elige un tema que te dé curiosidad "
        "o escribe tu duda con tus propias palabras."
    )

    st.subheader("Elige un tema para empezar")
    st.caption("Puedes empezar por lo que más te interese; no necesitas saber términos técnicos.")
    columnas = st.columns(3)
    for indice, tema in enumerate(TEMAS):
        with columnas[indice % 3]:
            with st.container(border=True):
                st.markdown(f"### {TITULOS_TEMA[tema]}")
                st.write(DESCRIPCIONES_TEMA[tema])
                st.button(
                    "Explorar tema",
                    key=f"abrir_{tema}",
                    on_click=abrir_tema,
                    args=(tema,),
                    use_container_width=True,
                )

    st.divider()
    st.subheader("Así te ayuda el tutor")
    pasos = st.columns(4)
    for columna, numero, titulo, detalle in zip(
        pasos,
        ("1", "2", "3", "4"),
        ("Pregunta", "Entiende", "Mira un ejemplo", "Comprueba"),
        (
            "Escribe la duda como te salga.",
            "Recibe una explicación sencilla.",
            "Conecta la idea con algo cotidiano.",
            "Responde una pregunta breve para repasar.",
        ),
    ):
        with columna:
            st.markdown(f"**{numero}. {titulo}**")
            st.caption(detalle)

    st.divider()
    st.subheader("Laboratorios")
    st.caption("El estado sale del catálogo. Un módulo en desarrollo no se presenta como si ya funcionara.")
    tarjetas = st.columns(2)
    for indice, modulo in enumerate(modulos()):
        with tarjetas[indice % 2]:
            with st.container(border=True):
                st.markdown(f"### {modulo['titulo']}")
                st.caption(f"{etiqueta_estado(bool(modulo['listo']))} · {modulo['responsable']}")
                st.write(str(modulo["resumen"]))
                st.button(
                    "Abrir",
                    key=f"modulo_{modulo['clave']}",
                    on_click=abrir_modulo,
                    args=(str(modulo["clave"]),),
                    use_container_width=True,
                )


def mostrar_tema() -> None:
    st.title("Explora un tema")
    if "selector_tema" not in st.session_state:
        tema_inicial = st.session_state.get("tema_seleccionado", TEMAS[0])
        st.session_state["selector_tema"] = tema_inicial if tema_inicial in TEMAS else TEMAS[0]
    tema = st.selectbox(
        "¿Qué te interesa aprender?",
        options=TEMAS,
        format_func=lambda clave: TITULOS_TEMA[clave],
        key="selector_tema",
    )
    st.session_state["tema_seleccionado"] = tema

    contenido = obtener_tutor_contenido(tema)
    st.subheader(contenido.titulo)
    st.markdown("**La idea principal**")
    st.write(contenido.explicacion)

    izquierda, derecha = st.columns(2)
    with izquierda:
        st.markdown("**Una comparación sencilla**")
        st.write(contenido.analogia)
    with derecha:
        st.markdown("**Un ejemplo**")
        st.write(contenido.ejemplo)

    st.info(f"**Comprueba lo que entendiste:** {contenido.pregunta_comprobacion}")
    st.button(
        "Preguntarle al tutor sobre este tema",
        type="primary",
        on_click=preguntar_sobre_tema,
        args=(tema,),
    )


def mostrar_tutor() -> None:
    st.title("Pregunta al tutor")
    st.write(
        "Escribe tu duda como se la preguntarías a un docente. El tutor identifica "
        "el tema y te responde con una explicación sencilla, una analogía, un ejemplo "
        "y una pregunta para repasar."
    )
    st.caption(
        "Temas disponibles: procesos, memoria RAM, kernel, comandos Linux y archivos. "
        "No necesitas escribir palabras técnicas."
    )

    with st.form("formulario_tutor", clear_on_submit=False):
        pregunta = st.text_area(
            "¿Qué te confunde o te da curiosidad?",
            placeholder="Ej.: ¿Qué es un proceso?",
            max_chars=500,
            height=100,
            key="pregunta_tutor",
        )
        enviar = st.form_submit_button("Consultar al tutor", type="primary")

    if not enviar:
        return
    if not pregunta.strip():
        st.warning("Escribe una pregunta para continuar.")
        return

    with st.expander("Cómo prepara el modelo tu pregunta"):
        st.write(
            "Antes de clasificar, el tutor normaliza el texto: quita tildes, "
            "pasa a minúsculas, elimina signos y deja un solo espacio entre palabras. "
            "No borra palabras como «qué es», porque también aportan contexto."
        )
        st.markdown("**Pregunta original**")
        st.write(pregunta.strip())
        st.markdown("**Texto que ve el clasificador**")
        st.code(normalizar_texto(pregunta), language=None)

    try:
        respuesta = obtener_tutor().responder(pregunta)
    except FileNotFoundError:
        st.error("No encuentro el modelo. Ejecuta `python -m src.train` desde la carpeta del proyecto.")
        return
    except PreguntaInvalidaError as error:
        st.warning(str(error))
        return

    st.subheader(respuesta.titulo)
    st.write(respuesta.explicacion)
    if respuesta.requiere_reformular:
        if respuesta.intencion_sugerida:
            st.warning(
                "La confianza es baja para responder con seguridad. "
                f"El clasificador se inclinó por «{respuesta.intencion_sugerida}», "
                "pero no alcanza el umbral. Menciona un concepto concreto, como proceso, "
                "memoria RAM, kernel, comando o archivo."
            )
        else:
            st.warning(
                "Esa pregunta queda fuera de los cinco temas del tutor. "
                "Prueba con procesos, memoria, kernel, comandos o archivos."
            )
    else:
        izquierda, derecha = st.columns(2)
        with izquierda:
            st.markdown("**Analogía**")
            st.write(respuesta.analogia)
        with derecha:
            st.markdown("**Ejemplo**")
            st.write(respuesta.ejemplo)
        st.info(f"Comprueba lo aprendido: {respuesta.pregunta_comprobacion}")

    if respuesta.intencion_sugerida:
        st.caption(
            f"Tema sugerido: {respuesta.intencion_sugerida} · "
            f"Confianza del clasificador: {respuesta.confianza:.0%}"
        )


def obtener_terminal():
    from src.modules.terminal import TerminalSimulada

    if "terminal" not in st.session_state:
        st.session_state["terminal"] = TerminalSimulada()
    return st.session_state["terminal"]


def reiniciar_terminal() -> None:
    from src.modules.terminal import TerminalSimulada

    st.session_state["terminal"] = TerminalSimulada()
    st.session_state["historial_terminal"] = []


def conectar_terminal(terminal) -> None:
    """Enlaza ps, top, free y kill con los laboratorios de esta sesión, como hace la API."""
    simulador = obtener_procesos()
    memoria = obtener_memoria()
    terminal.contexto = {
        "procesos": simulador.consultar().datos["procesos"],
        "memoria": memoria.consultar().datos,
    }
    terminal.al_finalizar = lambda pid: simulador.transicionar(pid, "Terminado")


def mostrar_terminal() -> None:
    modulo = buscar_modulo("terminal")
    if modulo is None or not modulo["listo"]:
        mostrar_en_desarrollo("terminal")
        return

    st.title(str(modulo["titulo"]))
    st.caption(f"{modulo['resumen']} Responsable: {modulo['responsable']}.")
    st.write(
        "La sesión empieza en `/home/estudiante`, donde ya hay `documentos/` y `bienvenida.txt`. "
        "Escribe `help` para ver los comandos: archivos (`pwd`, `ls`, `cd`, `mkdir`, `touch`, `cat`, "
        "`cp`, `mv`, `rm`), sistema (`ps`, `top`, `free`, `df`, `kill`, `whoami`) y sesión "
        "(`echo`, `history`, `clear`). Nada de esto se ejecuta en tu computadora."
    )
    st.caption(
        "`ps`, `top` y `kill` usan los procesos que creaste en Procesos; `free` usa la RAM "
        "ficticia de Memoria."
    )

    historial: list[dict[str, str | bool]] = st.session_state.setdefault("historial_terminal", [])
    terminal = obtener_terminal()
    ruta = str(terminal.ejecutar("pwd").datos["ruta_actual"])
    lineas: list[str] = []
    for item in historial:
        lineas.append(f"{item['ruta']} $ {item['linea']}")
        if item["salida"]:
            lineas.append(str(item["salida"]))
        if item["ok"] and item["explicacion"]:
            lineas.append(f"# {item['explicacion']}")
        elif not item["ok"]:
            lineas.append(str(item["mensaje"]))
    st.code("\n".join(lineas) if lineas else f"{ruta} $", language="bash")

    with st.form("formulario_terminal", clear_on_submit=True):
        linea = st.text_input("Comando", placeholder="mkdir practicas")
        enviar = st.form_submit_button("Ejecutar", type="primary")

    if enviar:
        conectar_terminal(terminal)
        resultado = terminal.ejecutar(linea)
        datos = resultado.datos
        if datos.get("limpiar_pantalla"):
            st.session_state["historial_terminal"] = []
        else:
            historial.append(
                {
                    "linea": linea.strip(),
                    "ruta": ruta,
                    "salida": datos.get("salida", ""),
                    "explicacion": datos.get("explicacion", ""),
                    "mensaje": resultado.mensaje,
                    "ok": resultado.ok,
                }
            )
        st.rerun()

    st.button("Nueva sesión", on_click=reiniciar_terminal)


def obtener_retos():
    from src.modules.quizzes import SesionRetos

    if "retos" not in st.session_state:
        st.session_state["retos"] = SesionRetos()
    return st.session_state["retos"]


def reiniciar_retos() -> None:
    from src.modules.quizzes import SesionRetos

    st.session_state["retos"] = SesionRetos()
    st.session_state.pop("ultima_retro_reto", None)


def mostrar_retos() -> None:
    modulo = buscar_modulo("retos")
    if modulo is None or not modulo["listo"]:
        mostrar_en_desarrollo("retos")
        return

    st.title(str(modulo["titulo"]))
    st.caption(f"{modulo['resumen']} Responsable: {modulo['responsable']}.")
    sesion = obtener_retos()
    resumen = sesion.resumen().datos
    st.caption(f"Puntaje: {resumen['puntaje']} de {resumen['respondidas']} respondidas.")

    retro = st.session_state.get("ultima_retro_reto")
    if retro:
        if retro["acierto"]:
            st.success(retro["mensaje"])
        else:
            st.error(f"{retro['mensaje']} La opción correcta era: {retro['correcta']}.")
        st.write(retro["explicacion"])

    actual = sesion.siguiente_pregunta()
    datos = actual.datos
    if datos.get("finalizado"):
        st.subheader("Resumen")
        st.write(actual.mensaje)
        temas = datos.get("temas_a_reforzar") or []
        if temas:
            st.warning("Conviene repasar: " + ", ".join(temas) + ".")
        else:
            st.success("No hay temas pendientes de reforzar.")
        st.button("Empezar de nuevo", on_click=reiniciar_retos)
        return

    pregunta = datos["pregunta"]
    st.subheader(f"Pregunta {datos['numero']} de {datos['total']}")
    st.caption(TITULOS_TEMA.get(pregunta["tema"], pregunta["tema"]))
    st.write(pregunta["enunciado"])
    with st.form("formulario_reto"):
        opcion = st.radio("Elige una opción", pregunta["opciones"], index=None)
        enviar = st.form_submit_button("Responder", type="primary")
    if not enviar:
        return
    if opcion is None:
        st.warning("Elige una opción antes de responder.")
        return
    resultado = sesion.responder(pregunta["id"], pregunta["opciones"].index(opcion))
    if not resultado.ok:
        st.warning(resultado.mensaje)
        return
    st.session_state["ultima_retro_reto"] = {
        "acierto": bool(resultado.datos["acierto"]),
        "mensaje": resultado.mensaje,
        "explicacion": resultado.datos["explicacion"],
        "correcta": pregunta["opciones"][resultado.datos["opcion_correcta"]],
    }
    st.rerun()


def obtener_procesos():
    from src.modules.processes import SimuladorProcesos

    if "simulador_procesos" not in st.session_state:
        st.session_state["simulador_procesos"] = SimuladorProcesos()
    return st.session_state["simulador_procesos"]


def reiniciar_procesos() -> None:
    from src.modules.processes import SimuladorProcesos

    st.session_state["simulador_procesos"] = SimuladorProcesos()
    st.session_state.pop("aviso_procesos", None)


def mostrar_procesos() -> None:
    from src.modules.processes import ESTADOS

    modulo = buscar_modulo("procesos")
    if modulo is None or not modulo["listo"]:
        mostrar_en_desarrollo("procesos")
        return

    st.title(str(modulo["titulo"]))
    st.caption(f"{modulo['resumen']} Responsable: {modulo['responsable']}.")
    st.write(
        "Un proceso nace en Nuevo. De ahí puede pasar a Listo, luego a Ejecutando, "
        "y desde Ejecutando a Esperando, de vuelta a Listo o a Terminado. "
        "Esperando solo vuelve a Listo."
    )
    simulador = obtener_procesos()
    aviso = st.session_state.get("aviso_procesos")
    if aviso:
        (st.success if aviso[0] else st.warning)(str(aviso[1]))

    with st.form("crear_proceso", clear_on_submit=True):
        nombre = st.text_input("Nombre del proceso", placeholder="navegador")
        crear = st.form_submit_button("Crear proceso", type="primary")
    if crear:
        resultado = simulador.crear(nombre)
        st.session_state["aviso_procesos"] = (resultado.ok, resultado.mensaje)
        st.rerun()

    estado = simulador.consultar().datos
    procesos = estado["procesos"]
    if not procesos:
        st.info("Todavía no hay procesos. Crea uno para ver cómo cambia de estado.")
    for proceso in procesos:
        with st.container(border=True):
            st.markdown(f"**{proceso['id']}. {proceso['nombre']}** — {proceso['estado']}")
            st.caption(
                f"CPU didáctica {proceso.get('cpu', 0)} % · "
                f"memoria {proceso.get('memoria_mb', 0)} MB · "
                f"prioridad {proceso.get('prioridad', 0)} · "
                f"turnos {proceso.get('turnos', 0)} · "
                f"{'esencial' if proceso.get('esencial') else 'no esencial'}"
            )
            if proceso["estado"] == "Terminado":
                st.caption("Ya terminó. No admite otra transición.")
                continue
            with st.form(f"transicion_{proceso['id']}"):
                destino = st.selectbox(
                    "Pasar a",
                    [candidato for candidato in ESTADOS if candidato != proceso["estado"]],
                    key=f"destino_{proceso['id']}",
                )
                aplicar = st.form_submit_button("Aplicar transición")
            if aplicar:
                resultado = simulador.transicionar(proceso["id"], destino)
                st.session_state["aviso_procesos"] = (resultado.ok, resultado.mensaje)
                st.rerun()

    historial = estado["historial"]
    if historial:
        with st.expander("Historial de transiciones"):
            for paso in historial:
                origen = paso["desde"] or "creación"
                st.write(f"Proceso {paso['proceso_id']}: {origen} → {paso['hacia']}. {paso['explicacion']}")
    st.button("Vaciar simulador", on_click=reiniciar_procesos)


def obtener_memoria():
    from src.modules.memory import LaboratorioMemoria

    if "laboratorio_memoria" not in st.session_state:
        st.session_state["laboratorio_memoria"] = LaboratorioMemoria()
    return st.session_state["laboratorio_memoria"]


def reiniciar_memoria() -> None:
    from src.modules.memory import LaboratorioMemoria

    st.session_state["laboratorio_memoria"] = LaboratorioMemoria()
    st.session_state.pop("aviso_memoria", None)


def mostrar_memoria() -> None:
    modulo = buscar_modulo("memoria")
    if modulo is None or not modulo["listo"]:
        mostrar_en_desarrollo("memoria")
        return

    st.title(str(modulo["titulo"]))
    st.caption(f"{modulo['resumen']} Responsable: {modulo['responsable']}.")
    st.write("La RAM de este laboratorio es ficticia: 100 MB. No usa la memoria de tu computadora.")
    memoria = obtener_memoria()
    aviso = st.session_state.get("aviso_memoria")
    if aviso:
        (st.success if aviso[0] else st.warning)(str(aviso[1]))

    estado = memoria.consultar().datos
    total = int(estado["total_mb"])
    usado = int(estado["usado_mb"])
    libre = int(estado["libre_mb"])
    st.progress(usado / total if total else 0.0)
    st.caption(f"{usado} MB usados · {libre} MB libres · {total} MB en total")

    with st.form("asignar_bloque", clear_on_submit=False):
        proceso_id = st.number_input("Identificador del proceso", min_value=1, step=1, value=1)
        megabytes = st.number_input("Tamaño del bloque (MB)", min_value=1, max_value=total, step=1, value=10)
        asignar = st.form_submit_button("Asignar bloque", type="primary")
    if asignar:
        resultado = memoria.asignar(int(proceso_id), int(megabytes))
        st.session_state["aviso_memoria"] = (resultado.ok, resultado.mensaje)
        st.rerun()

    bloques = estado["bloques"]
    if not bloques:
        st.info("No hay bloques asignados.")
    for bloque in bloques:
        columnas = st.columns([4, 1])
        with columnas[0]:
            st.write(
                f"Bloque {bloque['id']} · proceso {bloque['proceso_id']} · {bloque['megabytes']} MB"
            )
        with columnas[1]:
            if st.button("Liberar", key=f"liberar_{bloque['id']}"):
                resultado = memoria.liberar(int(bloque["id"]))
                st.session_state["aviso_memoria"] = (resultado.ok, resultado.mensaje)
                st.rerun()
    st.button("Vaciar memoria", on_click=reiniciar_memoria)
    mostrar_memoria_virtual()


def mostrar_memoria_virtual() -> None:
    from src.modules.memoria_virtual import MemoriaVirtual

    st.divider()
    st.subheader("Memoria virtual")
    st.caption(
        "Otro modelo: 6 páginas y 4 marcos. FIFO manda la página más antigua a un disco ficticio. "
        "No es la RAM de 100 MB ni el disco de esta computadora."
    )
    if "memoria_virtual" not in st.session_state:
        st.session_state["memoria_virtual"] = MemoriaVirtual()
    virtual = st.session_state["memoria_virtual"]
    aviso = st.session_state.get("aviso_virtual")
    if aviso:
        (st.success if aviso[0] else st.warning)(str(aviso[1]))
    datos = virtual.consultar().datos
    st.write(
        f"Fallos {datos['fallos']} · aciertos {datos['aciertos']} · intercambios {datos['intercambios']}"
    )
    pagina = st.number_input("Página", min_value=0, max_value=5, step=1, value=0, key="pagina_virtual")
    if st.button("Acceder a la página"):
        resultado = virtual.acceder(int(pagina))
        st.session_state["aviso_virtual"] = (resultado.ok, resultado.mensaje)
        st.rerun()
    for marco in datos["marcos"]:
        ocupante = "libre" if marco["pagina"] is None else f"página {marco['pagina']}"
        st.write(f"Marco {marco['marco']}: {ocupante}")
    disco = datos["intercambio"]
    st.write("Intercambio: " + (", ".join(f"página {item['pagina']}" for item in disco) or "vacío"))
    if st.button("Reiniciar memoria virtual"):
        virtual.reiniciar()
        st.session_state["aviso_virtual"] = (True, "La memoria virtual volvió al estado inicial.")
        st.rerun()


def main() -> None:
    aplicar_estilo()
    with st.sidebar:
        st.title("EduSO AI")
        vista = st.radio("Navegación", VISTAS, key="navegacion")
        st.divider()
        st.caption("Aprende con una idea, una comparación y un ejemplo.")
        for modulo in modulos():
            st.caption(f"{etiqueta_estado(bool(modulo['listo']))}: {modulo['titulo']}")

    if vista == "Inicio":
        mostrar_inicio()
    elif vista == "Explorar temas":
        mostrar_tema()
    elif vista == "Tutor IA":
        mostrar_tutor()
    elif vista == "Procesos":
        mostrar_procesos()
    elif vista == "Memoria":
        mostrar_memoria()
    elif vista == "Terminal":
        mostrar_terminal()
    else:
        mostrar_retos()


if __name__ == "__main__":
    main()

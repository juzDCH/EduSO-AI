"""Pruebas del árbol ficticio y de los comandos de terminal."""

import json
import unittest

from src.modules.terminal import TerminalSimulada


class PruebasTerminal(unittest.TestCase):
    def setUp(self) -> None:
        self.terminal = TerminalSimulada()

    def test_crear_listar_y_navegar(self) -> None:
        self.assertEqual(self.terminal.ejecutar("pwd").datos["salida"], "/home/estudiante")
        self.assertTrue(self.terminal.ejecutar('mkdir "mis tareas"').ok)
        self.assertTrue(self.terminal.ejecutar('cd "mis tareas"').ok)
        self.assertTrue(self.terminal.ejecutar("touch ./notas.txt").ok)
        self.assertTrue(self.terminal.ejecutar("touch notas.txt").ok)
        self.assertEqual(self.terminal.ejecutar('ls "/home/estudiante/mis tareas"').datos["salida"], "notas.txt")
        self.assertEqual(self.terminal.ejecutar("cd ..").datos["ruta_actual"], "/home/estudiante")
        self.assertIn("mis tareas/", self.terminal.ejecutar("ls").datos["salida"].splitlines())
        self.assertEqual(self.terminal.ejecutar("cd /../../").datos["ruta_actual"], "/")
        self.assertEqual(self.terminal.ejecutar("cd").datos["ruta_actual"], "/home/estudiante")
        self.assertTrue(self.terminal.ejecutar('rm "/home/estudiante/mis tareas/notas.txt"').ok)
        self.assertNotIn("notas.txt", self.terminal.ejecutar('ls "/home/estudiante/mis tareas"').datos["salida"])
        self.assertFalse(self.terminal.ejecutar("rm documentos").ok)

    def test_clear_solicita_limpiar_sin_cambiar_el_estado(self) -> None:
        self.assertTrue(self.terminal.ejecutar("cd documentos").ok)
        resultado = self.terminal.ejecutar("clear")
        self.assertTrue(resultado.ok)
        self.assertTrue(resultado.datos["limpiar_pantalla"])
        self.assertEqual(resultado.datos["salida"], "")
        self.assertEqual(resultado.datos["ruta_actual"], "/home/estudiante/documentos")
        self.assertTrue(resultado.datos["explicacion"])
        json.dumps(resultado.a_dict())

    def test_entradas_invalidas_no_modifican_el_estado(self) -> None:
        inicial = self.terminal.ejecutar("ls").datos["salida"]
        comandos_invalidos = (
            "", "pwd extra", "mkdir", "touch a b", "ls -l", "cd ''", 'cd "abierta',
            "cd inexistente/..", "cd bienvenida.txt/..", "mkdir inexistente/hijo",
            "mkdir bienvenida.txt", "touch documentos", "touch archivo/",
            "mkdir /", "touch .", "cd /etc",
            "touch prohibido; pwd", "touch prohibido > salida",
        )
        for comando in comandos_invalidos:
            with self.subTest(comando=comando):
                resultado = self.terminal.ejecutar(comando)
                self.assertFalse(resultado.ok)
                self.assertTrue(resultado.mensaje)
                self.assertEqual(resultado.datos["ruta_actual"], "/home/estudiante")
                self.assertEqual(self.terminal.ejecutar("ls").datos["salida"], inicial)

    def test_instancias_mantienen_sesiones_aisladas(self) -> None:
        otra = TerminalSimulada()
        self.assertTrue(self.terminal.ejecutar("mkdir privado").ok)
        self.assertTrue(self.terminal.ejecutar("cd privado").ok)
        self.assertFalse(otra.ejecutar("cd privado").ok)
        self.assertEqual(otra.ejecutar("pwd").datos["salida"], "/home/estudiante")

import asyncio
import platform
import pygame
import random
import os
import wave
import struct
import math

# Sonido de confirmación en Windows
if platform.system() == "Windows":
    try:
        import winsound
    except Exception:
        winsound = None
else:
    winsound = None

# Configuración inicial
ANCHO = 800
ALTO = 600
TAMANO_CELDA = 20
FPS = 15  # Controla la velocidad del juego

# Colores
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
ROJO = (255, 0, 0)
VERDE = (0, 255, 0)

class SnakeGame:
    def __init__(self):
        pygame.init()
        # Inicializar el mezclador de audio (si es posible)
        try:
            pygame.mixer.init()
        except Exception:
            # Si falla, seguimos sin audio
            pass
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Snake")
        self.reloj = pygame.time.Clock()
        
        # Inicializar serpiente
        self.snake = [(ANCHO // 2, ALTO // 2)]  # Lista de coordenadas (x, y)
        self.direccion = (1, 0)  # Dirección inicial: derecha (dx, dy)
        self.comida = self.generar_comida()
        self.puntuacion = 0
        self.fuente = pygame.font.SysFont("arial", 36)
        self.game_over = False
        # Estado para mostrar mensaje de reinicio temporalmente
        self.show_restart_message = False
        self.restart_msg_time = 0
        # Ruta del archivo de música de fondo (en la misma carpeta del script)
        self.music_path = os.path.join(os.path.dirname(__file__), "bg_music.wav")
    
    def generar_comida(self):
        # Generar comida en una posición aleatoria en la cuadrícula
        while True:
            x = random.randrange(0, ANCHO, TAMANO_CELDA)
            y = random.randrange(0, ALTO, TAMANO_CELDA)
            if (x, y) not in self.snake:
                return (x, y)

    def start_screen(self):
        """Muestra una pantalla de inicio y espera a que el jugador presione
        SPACE o ENTER para comenzar. Devuelve True si comienza, False si se sale.
        """
        titulo_font = pygame.font.SysFont("arial", 72)
        instr_font = pygame.font.SysFont("arial", 28)
        while True:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    return False
                elif evento.type == pygame.KEYDOWN:
                    if evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        return True
                    elif evento.key == pygame.K_ESCAPE:
                        pygame.quit()
                        return False

            # Dibujar pantalla de inicio
            self.pantalla.fill(NEGRO)
            texto_titulo = titulo_font.render("SNAKE", True, VERDE)
            texto_instr = instr_font.render("Presiona SPACE o ENTER para comenzar", True, BLANCO)
            texto_instr2 = instr_font.render("Esc para salir", True, BLANCO)

            # Centrar textos
            rect_titulo = texto_titulo.get_rect(center=(ANCHO // 2, ALTO // 2 - 40))
            rect_instr = texto_instr.get_rect(center=(ANCHO // 2, ALTO // 2 + 30))
            rect_instr2 = texto_instr2.get_rect(center=(ANCHO // 2, ALTO // 2 + 70))

            self.pantalla.blit(texto_titulo, rect_titulo)
            self.pantalla.blit(texto_instr, rect_instr)
            self.pantalla.blit(texto_instr2, rect_instr2)

            pygame.display.flip()
            self.reloj.tick(30)

    def generate_bg_music(self, path):
        """Genera un archivo WAV simple con una pequeña melodía si no existe.
        Esto evita dependencias externas y funciona en la mayoría de plataformas.
        """
        try:
            sample_rate = 22050
            duration = 4.0  # segundos
            amplitude = 16000
            # Notas (frecuencias en Hz) para una pequeña secuencia
            freqs = [440.0, 660.0, 880.0, 660.0]
            frames = []
            total_samples = int(sample_rate * duration)
            for i in range(total_samples):
                t = i / sample_rate
                # Determinar nota actual
                note_len = total_samples // len(freqs)
                idx = min(i // note_len, len(freqs) - 1)
                freq = freqs[idx]
                # Seno simple
                sample = amplitude * math.sin(2 * math.pi * freq * t)
                # Convertir a entero de 16 bits
                frames.append(struct.pack('<h', int(sample)))

            # Escribir WAV
            with wave.open(path, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)  # 16 bits
                wf.setframerate(sample_rate)
                wf.writeframes(b''.join(frames))
        except Exception:
            # No bloquear si falla la generación
            pass

    def start_music(self):
        """Carga y reproduce la música de fondo en bucle. Genera el WAV si no existe."""
        try:
            # Generar archivo si no existe
            if not os.path.isfile(self.music_path):
                self.generate_bg_music(self.music_path)
            # Intentar cargar y reproducir
            if pygame.mixer and os.path.isfile(self.music_path):
                try:
                    pygame.mixer.music.load(self.music_path)
                    pygame.mixer.music.set_volume(0.2)
                    pygame.mixer.music.play(-1)
                except Exception:
                    pass
        except Exception:
            pass

    def stop_music(self):
        try:
            if pygame.mixer:
                pygame.mixer.music.stop()
        except Exception:
            pass
    
    def setup(self):
        self.pantalla.fill(NEGRO)  # Fondo negro
    
    def update_loop(self):
        # Manejo de eventos
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                return False
            # Manejar teclas siempre, pero solo cambiar dirección si no es game over
            elif evento.type == pygame.KEYDOWN:
                # Si estamos en estado de juego activo, permitir cambiar dirección
                if not self.game_over:
                    if evento.key == pygame.K_UP and self.direccion != (0, 1):
                        self.direccion = (0, -1)
                    elif evento.key == pygame.K_DOWN and self.direccion != (0, -1):
                        self.direccion = (0, 1)
                    elif evento.key == pygame.K_LEFT and self.direccion != (1, 0):
                        self.direccion = (-1, 0)
                    elif evento.key == pygame.K_RIGHT and self.direccion != (-1, 0):
                        self.direccion = (1, 0)
                # Si estamos en Game Over, permitir reiniciar con R
                if evento.key == pygame.K_r and self.game_over:
                    # Reiniciar juego
                    self.snake = [(ANCHO // 2, ALTO // 2)]
                    self.direccion = (1, 0)
                    self.comida = self.generar_comida()
                    self.puntuacion = 0
                    self.game_over = False
                    # Mostrar confirmación visual breve
                    self.show_restart_message = True
                    self.restart_msg_time = pygame.time.get_ticks()
                    # Sonido de confirmación en Windows (si disponible)
                    try:
                        if winsound:
                            winsound.Beep(1000, 150)
                    except Exception:
                        # No hacer nada si falla el sonido
                        pass
        
        if not self.game_over:
            # Mover la serpiente
            cabeza_x, cabeza_y = self.snake[0]
            nueva_cabeza = (cabeza_x + self.direccion[0] * TAMANO_CELDA, 
                           cabeza_y + self.direccion[1] * TAMANO_CELDA)
            
            # Verificar colisiones
            if (nueva_cabeza in self.snake or 
                nueva_cabeza[0] < 0 or nueva_cabeza[0] >= ANCHO or 
                nueva_cabeza[1] < 0 or nueva_cabeza[1] >= ALTO):
                self.game_over = True
            
            # Actualizar serpiente
            self.snake.insert(0, nueva_cabeza)
            
            # Verificar si comió comida
            if nueva_cabeza == self.comida:
                self.puntuacion += 1
                self.comida = self.generar_comida()
            else:
                self.snake.pop()
        
        # Dibujar elementos
        self.pantalla.fill(NEGRO)
        # Dibujar serpiente
        for segmento in self.snake:
            pygame.draw.rect(self.pantalla, VERDE, 
                            (segmento[0], segmento[1], TAMANO_CELDA, TAMANO_CELDA))
        # Dibujar comida
        pygame.draw.rect(self.pantalla, ROJO, 
                        (self.comida[0], self.comida[1], TAMANO_CELDA, TAMANO_CELDA))
        # Dibujar puntuación
        texto_puntuacion = self.fuente.render(f"Puntuación: {self.puntuacion}", True, BLANCO)
        self.pantalla.blit(texto_puntuacion, (10, 10))
        
        # Mostrar Game Over
        if self.game_over:
            texto_game_over = self.fuente.render("Game Over! Presiona R para reiniciar", True, BLANCO)
            self.pantalla.blit(texto_game_over, (ANCHO // 2 - 200, ALTO // 2))
        # Mostrar mensaje de reinicio breve si corresponde
        if self.show_restart_message:
            ahora = pygame.time.get_ticks()
            if ahora - self.restart_msg_time < 1000:  # 1 segundo
                texto_reinicio = self.fuente.render("Reiniciado!", True, BLANCO)
                self.pantalla.blit(texto_reinicio, (ANCHO // 2 - 80, ALTO // 2 + 40))
            else:
                self.show_restart_message = False
        
        pygame.display.flip()
        self.reloj.tick(FPS)
        return True

async def main():
    juego = SnakeGame()
    juego.setup()
    # Mostrar pantalla de inicio antes de comenzar
    inicio = juego.start_screen()
    if not inicio:
        return
    # Iniciar música de fondo si es posible
    try:
        juego.start_music()
    except Exception:
        pass
    while True:
        if not juego.update_loop():
            break
        await asyncio.sleep(1.0 / FPS)

if platform.system() == "Emscripten":
    asyncio.ensure_future(main())
else:
    if __name__ == "__main__":
        asyncio.run(main())
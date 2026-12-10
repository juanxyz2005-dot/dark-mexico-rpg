import pygame
import math
from settings import *

class Espectro:
    def __init__(self, x, y, min_x, max_x, vida_max=40, es_jefe=False):
        self.x = x
        self.y_base = y
        self.y = y
        self.min_x = min_x
        self.max_x = max_x
        self.vida_max = vida_max
        self.vida = vida_max
        self.es_jefe = es_jefe
        self.velocidad = 2.4 if not es_jefe else 3.2
        self.direccion = 1
        self.hurt_timer = 0
        self.ancho = 42
        self.alto = 58

    def obtener_rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.ancho, self.alto)

    def recibir_golpe(self, daño=20):
        if self.hurt_timer <= 0:
            self.vida -= daño
            self.hurt_timer = 15
            return True
        return False

    def actualizar(self, jugador_x):
        if self.hurt_timer > 0:
            self.hurt_timer -= 1

        # Si el jugador está cerca, lo persigue agresivamente dentro de su zona
        distancia = jugador_x - self.x
        if abs(distancia) < 260 and self.min_x <= self.x <= self.max_x:
            self.direccion = 1 if distancia > 0 else -1
            self.x += self.velocidad * 1.25 * self.direccion
        else:
            self.x += self.velocidad * self.direccion
            if self.x <= self.min_x:
                self.x = self.min_x
                self.direccion = 1
            elif self.x >= self.max_x:
                self.x = self.max_x
                self.direccion = -1

        # Flotación espectral sinusoidal
        self.y = self.y_base + math.sin(pygame.time.get_ticks() * 0.006 + self.x * 0.05) * 8

    def dibujar(self, pantalla):
        x, y = int(self.x), int(self.y)
        color_cuerpo = (255, 255, 255) if self.hurt_timer > 0 else (35, 18, 55)
        color_borde = (255, 80, 120) if self.hurt_timer > 0 else (160, 70, 220)

        # Aura espectral
        aura = pygame.Surface((60, 75), pygame.SRCALPHA)
        pygame.draw.ellipse(aura, (130, 40, 200, 65), (0, 0, 60, 75))
        pantalla.blit(aura, (x - 9, y - 8))

        # Túnica fantasmagórica con picos inferiores
        pts = [
            (x + 21, y),
            (x + 42, y + 18),
            (x + 38, y + 58),
            (x + 28, y + 48),
            (x + 21, y + 58),
            (x + 12, y + 48),
            (x + 4, y + 58),
            (x, y + 18)
        ]
        pygame.draw.polygon(pantalla, color_cuerpo, pts)
        pygame.draw.polygon(pantalla, color_borde, pts, 2)

        # Máscara calavérica y ojos brillantes
        pygame.draw.circle(pantalla, (220, 210, 235), (x + 21, y + 18), 10)
        ojo_offset = 4 if self.direccion == 1 else -4
        pygame.draw.circle(pantalla, (255, 40, 40), (x + 18 + ojo_offset, y + 17), 3)
        pygame.draw.circle(pantalla, (255, 40, 40), (x + 25 + ojo_offset, y + 17), 3)

        # Barra de vida individual flotante
        pygame.draw.rect(pantalla, NEGRO, (x, y - 12, self.ancho, 6))
        ancho_v = int(self.ancho * (max(0, self.vida) / self.vida_max))
        pygame.draw.rect(pantalla, (200, 50, 220), (x, y - 12, ancho_v, 6))
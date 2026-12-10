import pygame
from settings import *

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.ancho = 38
        self.alto = 64
        self.vel_x = 0
        self.vel_y = 0
        self.velocidad = 5.5
        self.fuerza_salto = -13.5
        self.gravedad = 0.65
        self.en_suelo = False
        self.mirando_derecha = True

        self.vida_max = 100
        self.vidas = 100
        self.estamina = 100.0
        self.invulnerable = 0

        self.atacando = 0
        self.esquivando = 0

    def obtener_rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.ancho, self.alto)

    def obtener_hitbox_espada(self):
        if self.atacando > 0:
            if self.mirando_derecha:
                return pygame.Rect(int(self.x + self.ancho), int(self.y + 10), 55, 45)
            else:
                return pygame.Rect(int(self.x - 55), int(self.y + 10), 55, 45)
        return None

    def atacar(self):
        if self.atacando == 0 and self.estamina >= 15:
            self.atacando = 14
            self.estamina -= 15

    def esquivar(self):
        if self.esquivando == 0 and self.estamina >= 25:
            self.esquivando = 12
            self.invulnerable = 18
            self.estamina -= 25

    def recibir_daño(self, cantidad=15):
        if self.invulnerable <= 0:
            self.vidas -= cantidad
            self.invulnerable = 45
            return True
        return False

    def actualizar(self, teclas, plataformas):
        if self.invulnerable > 0:
            self.invulnerable -= 1
        if self.atacando > 0:
            self.atacando -= 1
        if self.esquivando > 0:
            self.esquivando -= 1

        if self.estamina < 100:
            self.estamina = min(100.0, self.estamina + 0.45)

        self.vel_x = 0
        if self.esquivando > 0:
            self.vel_x = 12 if self.mirando_derecha else -12
        else:
            if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
                self.vel_x = -self.velocidad
                self.mirando_derecha = False
            if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
                self.vel_x = self.velocidad
                self.mirando_derecha = True

        if (teclas[pygame.K_SPACE] or teclas[pygame.K_w] or teclas[pygame.K_UP]) and self.en_suelo:
            self.vel_y = self.fuerza_salto
            self.en_suelo = False

        # Movimiento horizontal y límites
        self.x += self.vel_x
        self.x = max(10, min(ANCHO - self.ancho - 10, self.x))

        # Movimiento vertical y colisión con plataformas
        self.vel_y += self.gravedad
        self.y += self.vel_y
        self.en_suelo = False

        rect_j = self.obtener_rect()
        for plat in plataformas:
            if rect_j.colliderect(plat) and self.vel_y >= 0:
                if rect_j.bottom - self.vel_y <= plat.top + 15:
                    self.y = plat.top - self.alto
                    self.vel_y = 0
                    self.en_suelo = True

    def dibujar(self, pantalla):
        if self.invulnerable > 0 and (self.invulnerable // 3) % 2 == 0:
            return

        x, y = int(self.x), int(self.y)
        dir_sign = 1 if self.mirando_derecha else -1

        # Capa / Poncho ondeante detrás
        capa_pts = [
            (x + 19, y + 18),
            (x + 19 - dir_sign * 24, y + 48),
            (x + 19 - dir_sign * 10, y + 56)
        ]
        pygame.draw.polygon(pantalla, (120, 15, 25), capa_pts)

        # Traje de Charro Negro con botonadura de plata
        pygame.draw.rect(pantalla, (20, 20, 26), (x + 6, y + 16, 26, 36), border_radius=5)
        pygame.draw.rect(pantalla, (180, 180, 195), (x + 6, y + 16, 26, 36), 1, border_radius=5)
        for by in range(y + 22, y + 46, 7):
            pygame.draw.circle(pantalla, (220, 220, 235), (x + 19 + dir_sign * 6, by), 2)

        # Botas
        pygame.draw.rect(pantalla, (15, 15, 18), (x + 8, y + 52, 9, 12))
        pygame.draw.rect(pantalla, (15, 15, 18), (x + 21, y + 52, 9, 12))

        # Rostro espectral / calavérico y ojos brillantes
        pygame.draw.circle(pantalla, (235, 230, 220), (x + 19, y + 12), 10)
        ojo_x = x + 22 if self.mirando_derecha else x + 14
        pygame.draw.circle(pantalla, (255, 60, 60), (ojo_x, y + 11), 2)

        # Sombrero de Charro de ala ancha con filos dorados
        pygame.draw.ellipse(pantalla, (18, 18, 22), (x - 8, y + 2, 54, 9))
        pygame.draw.ellipse(pantalla, ORO_PALACIO, (x - 8, y + 2, 54, 9), 1)
        pygame.draw.rect(pantalla, (18, 18, 22), (x + 9, y - 6, 20, 9), border_radius=3)
        pygame.draw.line(pantalla, ORO_PALACIO, (x + 9, y + 1), (x + 29, y + 1), 2)

        # Espada bendita y tajo luminoso al atacar
        if self.atacando > 0:
            hb = self.obtener_hitbox_espada()
            surf_tajo = pygame.Surface((hb.width, hb.height), pygame.SRCALPHA)
            pygame.draw.ellipse(surf_tajo, (255, 215, 100, 160), (0, 5, hb.width, hb.height - 10))
            pygame.draw.ellipse(surf_tajo, (255, 255, 255, 220), (5, 12, hb.width - 10, hb.height - 24))
            pantalla.blit(surf_tajo, (hb.x, hb.y))
        else:
            espada_x = x + 30 if self.mirando_derecha else x + 8
            pygame.draw.line(pantalla, (210, 220, 235), (espada_x, y + 32), (espada_x + dir_sign * 22, y + 16), 3)
            pygame.draw.line(pantalla, ORO_PALACIO, (espada_x - 3, y + 32), (espada_x + 3, y + 32), 3)
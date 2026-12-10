import math
import pygame
from enemies import Espectro
from settings import ANCHO, LUZ_CANDELABRO, ORO_PALACIO, ORO_OSCURO


class NPC:

  def __init__(self, x, y, nombre, mision_texto, dialogo_completado):
    self.x = x
    self.y = y
    self.nombre = nombre
    self.mision_texto = mision_texto
    self.dialogo_completado = dialogo_completado
    self.rect = pygame.Rect(x, y, 42, 64)

  def dibujar(self, pantalla, fuente, cerca, mision_cumplida):
    x, y = int(self.x), int(self.y)
    pygame.draw.rect(
        pantalla, (40, 100, 130), (x + 4, y + 18, 34, 46), border_radius=8
    )
    pygame.draw.rect(
        pantalla, ORO_PALACIO, (x + 4, y + 18, 34, 46), 2, border_radius=8
    )
    pygame.draw.circle(pantalla, (245, 230, 210), (x + 21, y + 14), 11)
    pygame.draw.polygon(
        pantalla, ORO_PALACIO, [(x + 8, y + 8), (x + 21, y - 5), (x + 34, y + 8)]
    )

    simbolo = "✓" if mision_cumplida else "!"
    color_sim = (80, 240, 110) if mision_cumplida else (240, 200, 60)
    surf_sim = fuente.render(simbolo, True, color_sim)
    pantalla.blit(surf_sim, (x + 21 - surf_sim.get_width() // 2, y - 28))

    if cerca:
      texto = (
          "¡Misión cumplida! Tienes el Amuleto Sagrado."
          if mision_cumplida
          else self.mision_texto
      )
      surf_b = fuente.render(texto, True, (255, 255, 255))
      bg_rect = pygame.Rect(
          max(10, x - 160), y - 70, surf_b.get_width() + 24, 36
      )
      pygame.draw.rect(pantalla, (20, 12, 28), bg_rect, border_radius=6)
      pygame.draw.rect(pantalla, ORO_PALACIO, bg_rect, 2, border_radius=6)
      pantalla.blit(surf_b, (bg_rect.x + 12, bg_rect.y + 8))


class ObstaculoRPG:

  def __init__(self, x, y, ancho, alto, tipo="fuego_espectral"):
    self.rect = pygame.Rect(x, y, ancho, alto)
    self.tipo = tipo
    self.timer = 0

  def actualizar(self):
    self.timer += 1

  def dibujar(self, pantalla):
    if self.tipo == "trampa_energia":
      alpha_pulso = int(150 + 100 * math.sin(self.timer * 0.1))
      surf = pygame.Surface(
          (self.rect.width, self.rect.height), pygame.SRCALPHA
      )
      pygame.draw.rect(
          surf, (180, 40, 140, alpha_pulso), surf.get_rect(), border_radius=4
      )
      pygame.draw.rect(
          surf, (255, 215, 100, 200), surf.get_rect(), 2, border_radius=4
      )
      pantalla.blit(surf, (self.rect.x, self.rect.y))
    elif self.tipo == "fuego_espectral":
      color_llama = (
          (255, 120, 40) if (self.timer // 6) % 2 == 0 else (255, 60, 20)
      )
      pygame.draw.rect(
          pantalla, color_llama, self.rect, border_radius=self.rect.width // 2
      )
      pygame.draw.rect(pantalla, ORO_PALACIO, self.rect, 2, border_radius=4)


class BossClaus:

  def __init__(self, x, y):
    self.x = float(x)
    self.y = float(y)
    self.rect = pygame.Rect(int(x), int(y), 56, 92)
    self.vida_max = 180
    self.vida = 180
    self.velocidad = 3.6
    self.direccion = -1
    self.hurt_timer = 0
    self.escudo_activo = True
    self.proyectiles = []
    self.cooldown_disparo = 70

  def actualizar(self, jugador_x, jugador_y):
    if self.hurt_timer > 0:
      self.hurt_timer -= 1

    self.x += self.velocidad * self.direccion
    if self.x <= 180:
      self.x = 180
      self.direccion = 1
    elif self.x >= ANCHO - 220:
      self.x = ANCHO - 220
      self.direccion = -1

    self.rect.x = int(self.x)
    self.rect.y = int(self.y)

    self.cooldown_disparo -= 1
    if self.cooldown_disparo <= 0:
      self.cooldown_disparo = 65 if self.vida > 90 else 40
      dx = (jugador_x + 19) - (self.x + 28)
      dy = (jugador_y + 32) - (self.y + 40)
      dist = max(1, math.hypot(dx, dy))
      vel_p = 7.0
      self.proyectiles.append({
          "x": self.x + 28,
          "y": self.y + 40,
          "vx": (dx / dist) * vel_p,
          "vy": (dy / dist) * vel_p,
      })

    for p in self.proyectiles[:]:
      p["x"] += p["vx"]
      p["y"] += p["vy"]
      if p["x"] < 0 or p["x"] > ANCHO or p["y"] < 0 or p["y"] > 720:
        self.proyectiles.remove(p)

  def recibir_golpe(self, tiene_amuleto, danio=20):
    if self.hurt_timer > 0:
      return False
    if self.escudo_activo:
      if tiene_amuleto:
        self.escudo_activo = False
        self.hurt_timer = 20
        return True
      return False

    self.vida -= danio
    self.hurt_timer = 15
    if self.vida < 0:
      self.vida = 0
    return True

  def dibujar(self, pantalla, fuente):
    x, y = int(self.x), int(self.y)

    aura = pygame.Surface((100, 120), pygame.SRCALPHA)
    pygame.draw.ellipse(aura, (180, 20, 60, 85), (0, 0, 100, 120))
    pantalla.blit(aura, (x - 22, y - 14))

    color_saco = (255, 255, 255) if self.hurt_timer > 0 else (125, 20, 45)
    pygame.draw.rect(
        pantalla, color_saco, (x + 8, y + 26, 40, 48), border_radius=6
    )
    pygame.draw.rect(
        pantalla, ORO_PALACIO, (x + 8, y + 26, 40, 48), 2, border_radius=6
    )

    pygame.draw.line(
        pantalla, (230, 200, 50), (x + 28, y + 30), (x + 28, y + 66), 4
    )
    pygame.draw.circle(pantalla, (40, 180, 80), (x + 24, y + 40), 2)
    pygame.draw.circle(pantalla, (220, 60, 60), (x + 32, y + 45), 2)
    pygame.draw.circle(pantalla, (60, 120, 220), (x + 24, y + 52), 2)

    pygame.draw.rect(pantalla, (25, 25, 30), (x + 14, y + 74, 11, 16))
    pygame.draw.rect(pantalla, (25, 25, 30), (x + 31, y + 74, 11, 16))

    pygame.draw.circle(pantalla, (240, 215, 190), (x + 28, y + 15), 14)
    pygame.draw.circle(pantalla, (35, 25, 20), (x + 28, y + 10), 12)
    pygame.draw.rect(pantalla, (35, 25, 20), (x + 18, y + 8, 20, 8))
    ojo_x = x + 33 if self.direccion == 1 else x + 23
    pygame.draw.circle(pantalla, (20, 20, 20), (ojo_x, y + 14), 2)
    pygame.draw.circle(pantalla, ORO_PALACIO, (x + 28, y + 14), 5, 1)

    if self.escudo_activo:
      pygame.draw.ellipse(
          pantalla, (120, 220, 255), (x - 10, y - 8, 76, 104), 3
      )

    for p in self.proyectiles:
      px, py = int(p["x"]), int(p["y"])
      pygame.draw.circle(pantalla, (230, 50, 90), (px, py), 10)
      pygame.draw.circle(pantalla, ORO_PALACIO, (px, py), 5)

    pygame.draw.rect(
        pantalla, (0, 0, 0), (ANCHO // 2 - 200, 56, 400, 18), border_radius=4
    )
    ancho_v = int(396 * (self.vida / self.vida_max))
    pygame.draw.rect(
        pantalla,
        (190, 30, 60),
        (ANCHO // 2 - 198, 58, ancho_v, 14),
        border_radius=3,
    )
    pygame.draw.rect(
        pantalla, ORO_PALACIO, (ANCHO // 2 - 200, 56, 400, 18), 2, border_radius=4
    )
    lbl = fuente.render("FASE 1: CLAUDIA SHEINBAUM", True, ORO_PALACIO)
    pantalla.blit(lbl, (ANCHO // 2 - lbl.get_width() // 2, 34))


class BossAMLO:
  """Jefe Final Secreto / Segunda Fase tras derrotar a Sheinbaum"""

  def __init__(self, x, y):
    self.x = float(x)
    self.y = float(y)
    self.rect = pygame.Rect(int(x), int(y), 60, 96)
    self.vida_max = 260
    self.vida = 260
    self.velocidad = 4.2
    self.direccion = -1
    self.hurt_timer = 0
    self.proyectiles = []
    self.cooldown_disparo = 55

  def actualizar(self, jugador_x, jugador_y):
    if self.hurt_timer > 0:
      self.hurt_timer -= 1

    self.x += self.velocidad * self.direccion
    if self.x <= 150:
      self.x = 150
      self.direccion = 1
    elif self.x >= ANCHO - 210:
      self.x = ANCHO - 210
      self.direccion = -1

    self.rect.x = int(self.x)
    self.rect.y = int(self.y)

    # Ataque especial: ráfaga triple de energía dorada y guinda
    self.cooldown_disparo -= 1
    if self.cooldown_disparo <= 0:
      self.cooldown_disparo = 50 if self.vida > 130 else 35
      dx = (jugador_x + 19) - (self.x + 30)
      dy = (jugador_y + 32) - (self.y + 42)
      angulo_base = math.atan2(dy, dx)
      vel_p = 7.5
      for offset in (-0.22, 0.0, 0.22):
        ang = angulo_base + offset
        self.proyectiles.append({
            "x": self.x + 30,
            "y": self.y + 42,
            "vx": math.cos(ang) * vel_p,
            "vy": math.sin(ang) * vel_p,
        })

    for p in self.proyectiles[:]:
      p["x"] += p["vx"]
      p["y"] += p["vy"]
      if p["x"] < 0 or p["x"] > ANCHO or p["y"] < 0 or p["y"] > 720:
        self.proyectiles.remove(p)

  def recibir_golpe(self, _tiene_amuleto=True, danio=20):
    if self.hurt_timer > 0:
      return False
    self.vida -= danio
    self.hurt_timer = 14
    if self.vida < 0:
      self.vida = 0
    return True

  def dibujar(self, pantalla, fuente):
    x, y = int(self.x), int(self.y)

    # Aura suprema dorada y carmesí
    aura = pygame.Surface((115, 130), pygame.SRCALPHA)
    pygame.draw.ellipse(aura, (255, 190, 40, 95), (0, 0, 115, 130))
    pantalla.blit(aura, (x - 27, y - 18))

    # Traje oscuro formal
    color_traje = (255, 255, 255) if self.hurt_timer > 0 else (28, 30, 38)
    pygame.draw.rect(
        pantalla, color_traje, (x + 8, y + 28, 44, 50), border_radius=6
    )
    pygame.draw.rect(
        pantalla, ORO_PALACIO, (x + 8, y + 28, 44, 50), 2, border_radius=6
    )

    # Camisa blanca y Banda Presidencial tricolor cruzada
    pygame.draw.polygon(
        pantalla, (240, 240, 240), [(x + 24, y + 28), (x + 36, y + 28), (x + 30, y + 52)]
    )
    pygame.draw.line(pantalla, (0, 140, 60), (x + 12, y + 30), (x + 48, y + 72), 4)
    pygame.draw.line(pantalla, (255, 255, 255), (x + 14, y + 29), (x + 50, y + 71), 3)
    pygame.draw.line(pantalla, (210, 30, 40), (x + 16, y + 28), (x + 52, y + 70), 4)
    pygame.draw.circle(pantalla, ORO_PALACIO, (x + 32, y + 50), 4)

    # Pantalón
    pygame.draw.rect(pantalla, (20, 20, 25), (x + 14, y + 78, 12, 18))
    pygame.draw.rect(pantalla, (20, 20, 25), (x + 34, y + 78, 12, 18))

    # Rostro y cabello canoso característico
    pygame.draw.circle(pantalla, (238, 210, 185), (x + 30, y + 16), 15)
    pygame.draw.circle(pantalla, (235, 235, 240), (x + 30, y + 9), 13)
    pygame.draw.rect(pantalla, (235, 235, 240), (x + 17, y + 6, 26, 7), border_radius=3)

    # Ojos y expresión determinada
    ojo_x = x + 35 if self.direccion == 1 else x + 25
    pygame.draw.circle(pantalla, (20, 20, 20), (ojo_x, y + 15), 2)

    # Proyectiles en la arena
    for p in self.proyectiles:
      px, py = int(p["x"]), int(p["y"])
      pygame.draw.circle(pantalla, ORO_PALACIO, (px, py), 11)
      pygame.draw.circle(pantalla, (180, 20, 50), (px, py), 6)

    # Barra de vida del Jefe Final Supremo
    pygame.draw.rect(
        pantalla, (0, 0, 0), (ANCHO // 2 - 220, 56, 440, 20), border_radius=4
    )
    ancho_v = int(436 * (self.vida / self.vida_max))
    pygame.draw.rect(
        pantalla,
        (220, 160, 20),
        (ANCHO // 2 - 218, 58, ancho_v, 16),
        border_radius=3,
    )
    pygame.draw.rect(
        pantalla, ORO_PALACIO, (ANCHO // 2 - 220, 56, 440, 20), 2, border_radius=4
    )
    lbl = fuente.render(
        "JEFE SUPREMO FINAL (FASE 2): AMLO", True, ORO_PALACIO
    )
    pantalla.blit(lbl, (ANCHO // 2 - lbl.get_width() // 2, 34))


NIVELES = [
    {
        "nombre": "Nivel 1: El Pueblo Espectral (Estilo RPG)",
        "historia": (
            "Explora el poblado tradicional, esquiva trampas y toma pociones."
        ),
        "inicio": (80, 420),
        "plataformas": [
            pygame.Rect(0, 500, ANCHO, 220),
            pygame.Rect(180, 390, 230, 20),
            pygame.Rect(490, 310, 240, 20),
        ],
        "obstaculos": [
            ObstaculoRPG(350, 460, 30, 40, "fuego_espectral"),
            ObstaculoRPG(750, 460, 30, 40, "fuego_espectral"),
        ],
        "reliquias": [(290, 350), (610, 270)],
        "pociones": [(350, 350), (700, 250)],
        "enemigos": [
            Espectro(320, 435, 220, 520, 40, False),
            Espectro(640, 435, 540, 820, 40, False),
        ],
        "npc": NPC(
            140,
            436,
            "Anciano del Pueblo",
            "Busca las reliquias y pociones para sobrevivir en este mundo.",
            "¡Excelente, viajero! El portal está abierto.",
        ),
    },
    {
        "nombre": "Nivel 2: Los Alrededores del Valle RPG",
        "historia": (
            "Caminos de tierra y casas tradicionales. Reúne el Amuleto y"
            " pociones."
        ),
        "inicio": (80, 420),
        "plataformas": [
            pygame.Rect(0, 500, ANCHO, 220),
            pygame.Rect(140, 400, 200, 20),
            pygame.Rect(410, 315, 220, 20),
            pygame.Rect(680, 235, 200, 20),
        ],
        "obstaculos": [
            ObstaculoRPG(360, 360, 25, 140, "trampa_energia"),
            ObstaculoRPG(640, 280, 25, 140, "trampa_energia"),
        ],
        "reliquias": [(240, 360), (520, 275), (780, 195)],
        "pociones": [(200, 360), (600, 200)],
        "enemigos": [
            Espectro(350, 435, 200, 550, 60, False),
            Espectro(650, 435, 500, 830, 60, False),
        ],
        "npc": NPC(
            500,
            251,
            "Curandera Local",
            "Presiona [E] aquí para reclamar el Amuleto Supremo contra la Jefa.",
            "¡Amuleto en tu poder! Tienes la bendición del pueblo.",
        ),
    },
    {
        "nombre": "Nivel 3: La Plaza Central - Batalla Final",
        "historia": (
            "Duelo final en la plaza. ¡Prepárate para enfrentar el verdadero"
            " poder!"
        ),
        "inicio": (90, 420),
        "plataformas": [
            pygame.Rect(0, 500, ANCHO, 220),
            pygame.Rect(180, 380, 220, 20),
            pygame.Rect(500, 380, 220, 20),
        ],
        "obstaculos": [
            ObstaculoRPG(350, 450, 40, 50, "fuego_espectral"),
            ObstaculoRPG(720, 450, 40, 50, "fuego_espectral"),
        ],
        "reliquias": [],
        "pociones": [(350, 340), (650, 340)],
        "enemigos": [],
        "npc": None,
    },
]
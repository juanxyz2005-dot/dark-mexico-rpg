import math
import sys
import pygame
from enemies import Espectro
from level import NIVELES, BossAMLO, BossClaus
from player import Player
from settings import (
    AUDIO_ACTIVADO,
    BLANCO,
    LUZ_CANDELABRO,
    MARMOL_CLARO,
    MUSICA_FONDO,
    NEGRO,
    ORO_PALACIO,
    ROJO_BANDERA,
    SONIDO_ATAQUE,
    SONIDO_POCION,
    TERCIOPELO_ROJO,
)

pygame.init()
pygame.mixer.init()

# Resolución nativa en pantalla completa para evitar cierres en distintos monitores/proyectores
pantalla = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
ANCHO, ALTO = pantalla.get_size()

pygame.display.set_caption(
    "Dark Mexico: Leyendas de Medianoche (Pueblo RPG Edition)"
)
reloj = pygame.time.Clock()

fuente_hud = pygame.font.SysFont("Arial", 20, bold=True)
fuente_titulo = pygame.font.SysFont("Georgia", 36, bold=True)
fuente_sub = pygame.font.SysFont("Arial", 16)
fuente_boton = pygame.font.SysFont("Arial", 20, bold=True)


def cargar_sonido(nombre_archivo):
  if not AUDIO_ACTIVADO:
    return None
  try:
    return pygame.mixer.Sound(nombre_archivo)
  except (pygame.error, FileNotFoundError):
    return None


sonido_ataque = cargar_sonido(SONIDO_ATAQUE)
sonido_pocion = cargar_sonido(SONIDO_POCION)

if AUDIO_ACTIVADO:
  try:
    pygame.mixer.music.load(MUSICA_FONDO)
    pygame.mixer.music.set_volume(0.4)
    pygame.mixer.music.play(-1)
  except (pygame.error, FileNotFoundError):
    pass


def dibujar_texto(texto, fuente, color, x, y):
  borde = fuente.render(texto, True, NEGRO)
  principal = fuente.render(texto, True, color)
  for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
    pantalla.blit(borde, (x + dx, y + dy))
  pantalla.blit(principal, (x, y))


def dibujar_fondo_estilo_rpg_pueblo(nivel_idx, fase_amlo=False):
  if nivel_idx == 0:
    pantalla.fill((80, 65, 45))
    pygame.draw.rect(pantalla, (110, 90, 60), (120, 80, 640, 420))
    pygame.draw.rect(pantalla, (50, 80, 40), (120, 80, 640, 420), 4)
    pygame.draw.polygon(
        pantalla, (130, 105, 70), [(440, 30), (280, 90), (600, 90)]
    )
    pygame.draw.rect(pantalla, (95, 75, 50), (330, 90, 220, 80))
  elif nivel_idx == 1:
    pantalla.fill((55, 75, 45))
    pygame.draw.rect(pantalla, (95, 80, 55), (100, 70, 760, 430))
    pygame.draw.rect(pantalla, (35, 50, 25), (100, 70, 760, 430), 4)
    for tx in [180, 320, 620, 760]:
      pygame.draw.circle(pantalla, (30, 60, 25), (tx, 110), 35)
      pygame.draw.rect(pantalla, (70, 50, 35), (tx - 6, 120, 12, 40))
  else:
    if fase_amlo:
      pantalla.fill((45, 15, 25))
      pygame.draw.rect(pantalla, (75, 25, 40), (150, 60, 660, 440))
      pygame.draw.rect(pantalla, (255, 215, 0), (150, 60, 660, 440), 5)
    else:
      pantalla.fill((25, 30, 45))
      pygame.draw.rect(pantalla, (50, 55, 70), (150, 60, 660, 440))
      pygame.draw.rect(pantalla, ORO_PALACIO, (150, 60, 660, 440), 4)
    pygame.draw.circle(pantalla, (70, 70, 80), (480, 250), 30)
    pygame.draw.circle(pantalla, (30, 30, 35), (480, 250), 22)


def pantalla_pausa():
  reloj_pausa = pygame.time.Clock()
  while True:
    reloj_pausa.tick(60)
    overlay = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    pantalla.blit(overlay, (0, 0))

    t_pausa = fuente_titulo.render("JUEGO EN PAUSA", True, ORO_PALACIO)
    pantalla.blit(
        t_pausa, ((ANCHO - t_pausa.get_width()) // 2, ALTO // 2 - 120)
    )

    mouse_pos = pygame.mouse.get_pos()
    btn_continuar = pygame.Rect(ANCHO // 2 - 130, ALTO // 2 - 40, 260, 45)
    btn_salir = pygame.Rect(ANCHO // 2 - 130, ALTO // 2 + 20, 260, 45)

    color_cont = (
        (160, 45, 45)
        if btn_continuar.collidepoint(mouse_pos)
        else TERCIOPELO_ROJO
    )
    color_salir = (
        (70, 70, 80) if btn_salir.collidepoint(mouse_pos) else (40, 40, 45)
    )

    pygame.draw.rect(pantalla, color_cont, btn_continuar, border_radius=8)
    pygame.draw.rect(pantalla, ORO_PALACIO, btn_continuar, 2, border_radius=8)
    txt_c = fuente_boton.render("CONTINUAR", True, BLANCO)
    pantalla.blit(
        txt_c,
        (
            btn_continuar.centerx - txt_c.get_width() // 2,
            btn_continuar.centery - txt_c.get_height() // 2,
        ),
    )

    pygame.draw.rect(pantalla, color_salir, btn_salir, border_radius=8)
    pygame.draw.rect(pantalla, ORO_PALACIO, btn_salir, 2, border_radius=8)
    txt_s = fuente_boton.render("SALIR AL MENÚ", True, BLANCO)
    pantalla.blit(
        txt_s,
        (
            btn_salir.centerx - txt_s.get_width() // 2,
            btn_salir.centery - txt_s.get_height() // 2,
        ),
    )

    pygame.display.flip()

    for ev in pygame.event.get():
      if ev.type == pygame.QUIT:
        pygame.quit()
        sys.exit()
      if ev.type == pygame.KEYDOWN:
        if ev.key in (pygame.K_p, pygame.K_ESCAPE):
          return "continuar"
      if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
        if btn_continuar.collidepoint(ev.pos):
          return "continuar"
        elif btn_salir.collidepoint(ev.pos):
          return "menu"


def pantalla_inicio():
  pygame.event.clear()
  while True:
    reloj.tick(60)
    pantalla.fill((45, 35, 25))
    velo = pygame.Surface((ANCHO, ALTO))
    velo.set_alpha(150)
    velo.fill(NEGRO)
    pantalla.blit(velo, (0, 0))

    t1 = fuente_titulo.render(
        "DARK MEXICO: LEYENDAS DE MEDIANOCHE", True, ORO_PALACIO
    )
    t_sub = fuente_sub.render(
        "Controles: [A/D] Mover | [ESPACIO] Saltar | [J] Espada | [L] Poder"
        " Especial | [P] Pausa",
        True,
        MARMOL_CLARO,
    )

    pantalla.blit(t1, ((ANCHO - t1.get_width()) // 2, 130))
    pantalla.blit(t_sub, ((ANCHO - t_sub.get_width()) // 2, 190))

    mouse_pos = pygame.mouse.get_pos()
    btn_jugar = pygame.Rect(ANCHO // 2 - 130, 260, 260, 50)
    btn_salir = pygame.Rect(ANCHO // 2 - 130, 340, 260, 50)

    color_jugar = (
        (160, 45, 45) if btn_jugar.collidepoint(mouse_pos) else TERCIOPELO_ROJO
    )
    color_salir = (
        (70, 70, 80) if btn_salir.collidepoint(mouse_pos) else (40, 40, 45)
    )

    pygame.draw.rect(pantalla, color_jugar, btn_jugar, border_radius=10)
    pygame.draw.rect(pantalla, ORO_PALACIO, btn_jugar, 2, border_radius=10)
    txt_j = fuente_boton.render("INICIAR AVENTURA", True, BLANCO)
    pantalla.blit(
        txt_j,
        (
            btn_jugar.centerx - txt_j.get_width() // 2,
            btn_jugar.centery - txt_j.get_height() // 2,
        ),
    )

    pygame.draw.rect(pantalla, color_salir, btn_salir, border_radius=10)
    pygame.draw.rect(pantalla, ORO_PALACIO, btn_salir, 2, border_radius=10)
    txt_s = fuente_boton.render("SALIR", True, BLANCO)
    pantalla.blit(
        txt_s,
        (
            btn_salir.centerx - txt_s.get_width() // 2,
            btn_salir.centery - txt_s.get_height() // 2,
        ),
    )

    pygame.display.flip()

    for ev in pygame.event.get():
      if ev.type == pygame.QUIT:
        pygame.quit()
        sys.exit()
      if ev.type == pygame.KEYDOWN and ev.key == pygame.K_RETURN:
        return
      if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
        if btn_jugar.collidepoint(ev.pos):
          return
        elif btn_salir.collidepoint(ev.pos):
          pygame.quit()
          sys.exit()


def cinematica_intro():
  lineas = [
      (
          "A medianoche, las sombras cubrieron el pueblo y los recintos"
          " sagrados..."
      ),
      (
          "Don Rodrigo (El Charro Negro) cabalgó desde las leyendas para"
          " liberar a su gente."
      ),
      (
          "Deberás reunir reliquias, hablar con los sabios y enfrentar a la"
          " Jefa Suprema..."
      ),
      (
          "¡Que comience la batalla en Dark Mexico! (Presiona ESPACIO o ENTER)"
      ),
  ]
  indice = 0
  alpha = 0
  pygame.event.clear()

  while indice < len(lineas):
    reloj.tick(60)
    pantalla.fill((15, 10, 14))

    pygame.draw.rect(
        pantalla, ORO_PALACIO, (60, 60, ANCHO - 120, ALTO - 120), 3
    )

    cx, cy = ANCHO // 2, ALTO // 2 - 40
    pygame.draw.circle(pantalla, (35, 25, 30), (cx, cy), 45)
    pygame.draw.ellipse(pantalla, ORO_PALACIO, (cx - 65, cy - 35, 130, 26), 3)
    pygame.draw.rect(pantalla, (90, 20, 30), (cx - 35, cy + 45, 70, 90))

    if alpha < 255:
      alpha = min(255, alpha + 8)

    texto_surf = fuente_hud.render(lineas[indice], True, BLANCO)
    texto_surf.set_alpha(alpha)
    pantalla.blit(
        texto_surf, ((ANCHO - texto_surf.get_width()) // 2, ALTO - 170)
    )

    hint_surf = fuente_sub.render(
        "[ESPACIO / ENTER] Siguiente   |   [ESC] Saltar cinemática",
        True,
        ORO_PALACIO,
    )
    pantalla.blit(hint_surf, ((ANCHO - hint_surf.get_width()) // 2, ALTO - 115))

    pygame.display.flip()

    for ev in pygame.event.get():
      if ev.type == pygame.QUIT:
        pygame.quit()
        sys.exit()
      if ev.type == pygame.KEYDOWN:
        if ev.key in (pygame.K_SPACE, pygame.K_RETURN):
          indice += 1
          alpha = 0
        elif ev.key == pygame.K_ESCAPE:
          return


def main_juego():
  while True:
    pantalla_inicio()
    cinematica_intro()
    nivel_actual = 0
    tiene_amuleto = False
    poder_desbloqueado = False

    def cargar_nivel(idx):
      datos = NIVELES[idx]
      px, py = datos["inicio"]
      enemigos_nuevos = [
          Espectro(e.x, e.y_base, e.min_x, e.max_x, e.vida_max, e.es_jefe)
          for e in datos["enemigos"]
      ]
      jefe_nuevo = BossClaus(580, 408) if idx == 2 else None

      return {
          "nombre": datos["nombre"],
          "historia": datos["historia"],
          "jugador": Player(px, py),
          "plataformas": datos["plataformas"],
          "obstaculos": datos["obstaculos"],
          "reliquias": [list(r) for r in datos["reliquias"]],
          "pociones": [list(p) for p in datos["pociones"]],
          "total_reliquias": len(datos["reliquias"]),
          "enemigos": enemigos_nuevos,
          "jefe": jefe_nuevo,
          "fase_final_amlo": False,
          "npc": datos["npc"],
          "rayos_jugador": [],
          "cooldown_poder": 0,
          "mensaje_evento": "",
          "timer_mensaje": 0,
      }

    estado = cargar_nivel(nivel_actual)

    while True:
      reloj.tick(60)
      teclas = pygame.key.get_pressed()

      if estado["cooldown_poder"] > 0:
        estado["cooldown_poder"] -= 1
      if estado["timer_mensaje"] > 0:
        estado["timer_mensaje"] -= 1

      for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
          pygame.quit()
          sys.exit()
        if ev.type == pygame.KEYDOWN:
          if ev.key == pygame.K_j:
            estado["jugador"].atacar()
            if sonido_ataque:
              sonido_ataque.play()
          elif (
              ev.key == pygame.K_l
              and poder_desbloqueado
              and estado["cooldown_poder"] == 0
          ):
            dir_x = getattr(estado["jugador"], "direccion", 1)
            if dir_x == 0:
              dir_x = 1
            estado["rayos_jugador"].append({
                "x": estado["jugador"].x + 20,
                "y": estado["jugador"].y + 28,
                "vx": 12.0 * dir_x,
            })
            estado["cooldown_poder"] = 22
            if sonido_ataque:
              sonido_ataque.play()
          elif ev.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_k):
            estado["jugador"].esquivar()
          elif ev.key in (pygame.K_p, pygame.K_ESCAPE):
            resultado = pantalla_pausa()
            if resultado == "menu":
              break
          elif ev.key == pygame.K_e and estado["npc"]:
            if abs(estado["jugador"].x - estado["npc"].x) < 110:
              tiene_amuleto = True
          elif ev.key == pygame.K_r:
            poder_desbloqueado = False
            estado = cargar_nivel(nivel_actual)
        if ev.type == pygame.MOUSEBUTTONDOWN:
          if ev.button == 1:
            estado["jugador"].atacar()
            if sonido_ataque:
              sonido_ataque.play()
          elif (
              ev.button == 3
              and poder_desbloqueado
              and estado["cooldown_poder"] == 0
          ):
            dir_x = getattr(estado["jugador"], "direccion", 1)
            if dir_x == 0:
              dir_x = 1
            estado["rayos_jugador"].append({
                "x": estado["jugador"].x + 20,
                "y": estado["jugador"].y + 28,
                "vx": 12.0 * dir_x,
            })
            estado["cooldown_poder"] = 22

      if (
          "resultado" in locals()
          and resultado == "menu"
          and not pygame.mouse.get_pressed()[0]
      ):
        resultado = None
        break

      estado["jugador"].actualizar(teclas, estado["plataformas"])
      rect_j = estado["jugador"].obtener_rect()
      hitbox_espada = estado["jugador"].obtener_hitbox_espada()

      for rayo in estado["rayos_jugador"][:]:
        rayo["x"] += rayo["vx"]
        if rayo["x"] < 0 or rayo["x"] > ANCHO:
          estado["rayos_jugador"].remove(rayo)
          continue
        if estado["jefe"] and estado["jefe"].rect.collidepoint(
            int(rayo["x"]), int(rayo["y"])
        ):
          if estado["jefe"].recibir_golpe(tiene_amuleto, danio=30):
            estado["rayos_jugador"].remove(rayo)
            if estado["jefe"].vida <= 0:
              estado["jefe"] = None

      for obs in estado["obstaculos"]:
        obs.actualizar()
        if rect_j.colliderect(obs.rect):
          estado["jugador"].recibir_daño(10)

      for poc in estado["pociones"][:]:
        if rect_j.collidepoint(poc[0], poc[1]):
          estado["pociones"].remove(poc)
          estado["jugador"].vidas = min(
              estado["jugador"].vida_max, estado["jugador"].vidas + 35
          )
          if sonido_pocion:
            sonido_pocion.play()

      for enemigo in estado["enemigos"][:]:
        enemigo.actualizar(estado["jugador"].x)
        rect_e = enemigo.obtener_rect()
        if hitbox_espada and hitbox_espada.colliderect(rect_e):
          if enemigo.recibir_golpe() and enemigo.vida <= 0:
            estado["enemigos"].remove(enemigo)
            continue
        if rect_j.colliderect(rect_e):
          estado["jugador"].recibir_daño(15)

      if estado["jefe"]:
        estado["jefe"].actualizar(estado["jugador"].x, estado["jugador"].y)
        if hitbox_espada and hitbox_espada.colliderect(estado["jefe"].rect):
          if estado["jefe"].recibir_golpe(tiene_amuleto, danio=20):
            if estado["jefe"].vida <= 0:
              estado["jefe"] = None

        if estado["jefe"]:
          if rect_j.colliderect(estado["jefe"].rect):
            estado["jugador"].recibir_daño(20)
          for p in estado["jefe"].proyectiles[:]:
            if rect_j.collidepoint(int(p["x"]), int(p["y"])):
              estado["jugador"].recibir_daño(15)
              estado["jefe"].proyectiles.remove(p)

      if (
          nivel_actual == 2
          and estado["jefe"] is None
          and not estado["fase_final_amlo"]
      ):
        estado["fase_final_amlo"] = True
        estado["jefe"] = BossAMLO(620, 404)
        estado["jugador"].vidas = estado["jugador"].vida_max
        estado["jugador"].estamina = 100.0
        poder_desbloqueado = True
        estado["mensaje_evento"] = (
            "¡SALUD RESTAURADA! DESBLOQUEASTE: RAYO DORADO [TECLA L]"
        )
        estado["timer_mensaje"] = 240
        if sonido_pocion:
          sonido_pocion.play()

      for rel in estado["reliquias"][:]:
        if rect_j.collidepoint(rel[0], rel[1]):
          estado["reliquias"].remove(rel)

      if estado["jugador"].vidas <= 0:
        pantalla.fill(NEGRO)
        t_go = fuente_titulo.render("HAS CAÍDO EN EL PUEBLO", True, ROJO_BANDERA)
        t_re = fuente_hud.render(
            "Presiona [R] para reiniciar el nivel", True, BLANCO
        )
        dibujar_texto(
            "HAS CAÍDO EN EL PUEBLO",
            fuente_titulo,
            ROJO_BANDERA,
            (ANCHO - t_go.get_width()) // 2,
            230,
        )
        dibujar_texto(
            "Presiona [R] para reiniciar el nivel",
            fuente_hud,
            BLANCO,
            (ANCHO - t_re.get_width()) // 2,
            300,
        )
        pygame.display.flip()
        esperando = True
        while esperando:
          for e in pygame.event.get():
            if e.type == pygame.QUIT:
              pygame.quit()
              sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_r:
              poder_desbloqueado = False
              estado = cargar_nivel(nivel_actual)
              esperando = False

      superado = False
      if nivel_actual == 0:
        superado = len(estado["enemigos"]) == 0 and len(estado["reliquias"]) == 0
      elif nivel_actual == 1:
        superado = (
            len(estado["enemigos"]) == 0
            and len(estado["reliquias"]) == 0
            and tiene_amuleto
        )
      elif nivel_actual == 2:
        superado = estado["fase_final_amlo"] and estado["jefe"] is None

      if superado:
        nivel_actual += 1
        if nivel_actual >= len(NIVELES):
          pantalla.fill(NEGRO)
          t_v1 = fuente_titulo.render(
              "¡MÉXICO LIBERADO POR COMPLETO!", True, ORO_PALACIO
          )
          e1 = fuente_sub.render(
              "Venciste a Claudia Sheinbaum y derrotaste al Jefe Supremo AMLO.",
              True,
              BLANCO,
          )
          e2 = fuente_sub.render(
              "El Charro Negro ha devuelto la paz eterna a todo el pueblo.",
              True,
              MARMOL_CLARO,
          )
          e3 = fuente_hud.render(
              "Presiona [ESC] para salir del juego", True, ORO_PALACIO
          )

          pantalla.blit(t_v1, ((ANCHO - t_v1.get_width()) // 2, 160))
          pantalla.blit(e1, ((ANCHO - e1.get_width()) // 2, 230))
          pantalla.blit(e2, ((ANCHO - e2.get_width()) // 2, 270))
          pantalla.blit(e3, ((ANCHO - e3.get_width()) // 2, 340))
          pygame.display.flip()

          while True:
            for e in pygame.event.get():
              if e.type == pygame.QUIT or (
                  e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE
              ):
                pygame.quit()
                sys.exit()
        else:
          vidas_guardadas = estado["jugador"].vidas
          estado = cargar_nivel(nivel_actual)
          estado["jugador"].vidas = vidas_guardadas

      dibujar_fondo_estilo_rpg_pueblo(
          nivel_actual, estado.get("fase_final_amlo", False)
      )

      for i, plat in enumerate(estado["plataformas"]):
        if i == 0:
          pygame.draw.rect(pantalla, (130, 110, 80), plat)
          for mx in range(0, ANCHO, 90):
            pygame.draw.line(
                pantalla, (90, 75, 55), (mx, 500), (mx - 30, 600), 2
            )
          pygame.draw.line(pantalla, ORO_PALACIO, (0, 500), (ANCHO, 500), 4)
        else:
          pygame.draw.rect(pantalla, (140, 115, 85), plat, border_radius=6)
          pygame.draw.rect(
              pantalla,
              (90, 60, 45),
              (
                  plat.x + 4,
                  plat.y + 4,
                  plat.width - 8,
                  plat.height - 8,
              ),
              border_radius=4,
          )

      for obs in estado["obstaculos"]:
        obs.dibujar(pantalla)

      for rx, ry in estado["reliquias"]:
        pygame.draw.circle(pantalla, ORO_PALACIO, (rx, ry), 11)
        pygame.draw.circle(pantalla, LUZ_CANDELABRO, (rx, ry), 6)
        pygame.draw.circle(pantalla, NEGRO, (rx, ry), 11, 1)

      for px, py in estado["pociones"]:
        pygame.draw.rect(
            pantalla, (230, 40, 40), (px - 8, py - 10, 16, 20), border_radius=4
        )
        pygame.draw.rect(
            pantalla, ORO_PALACIO, (px - 4, py - 14, 8, 4), border_radius=2
        )
        pygame.draw.circle(pantalla, (255, 255, 255), (px - 3, py - 3), 3)

      for rayo in estado["rayos_jugador"]:
        rx, ry = int(rayo["x"]), int(rayo["y"])
        pygame.draw.ellipse(pantalla, (255, 230, 80), (rx - 14, ry - 6, 28, 12))
        pygame.draw.ellipse(pantalla, BLANCO, (rx - 8, ry - 3, 16, 6))

      if estado["npc"]:
        cerca = abs(estado["jugador"].x - estado["npc"].x) < 110
        estado["npc"].dibujar(pantalla, fuente_sub, cerca, tiene_amuleto)

      for enemigo in estado["enemigos"]:
        enemigo.dibujar(pantalla)

      if estado["jefe"]:
        estado["jefe"].dibujar(pantalla, fuente_sub)

      estado["jugador"].dibujar(pantalla)

      if estado["timer_mensaje"] > 0:
        msg_surf = fuente_hud.render(
            estado["mensaje_evento"], True, (255, 240, 100)
        )
        dibujar_texto(
            estado["mensaje_evento"],
            fuente_hud,
            (255, 240, 100),
            (ANCHO - msg_surf.get_width()) // 2,
            100,
        )

      pygame.draw.rect(pantalla, NEGRO, (20, 14, 150, 14))
      ancho_vida = int(
          146 * (max(0, estado["jugador"].vidas) / estado["jugador"].vida_max)
      )
      pygame.draw.rect(pantalla, ROJO_BANDERA, (22, 16, ancho_vida, 10))
      dibujar_texto("HP", fuente_sub, BLANCO, 20, 30)

      txt_pociones = f"Pociones en mapa: {len(estado['pociones'])}"
      dibujar_texto(txt_pociones, fuente_sub, (255, 100, 100), 180, 12)

      if poder_desbloqueado:
        dibujar_texto(
            "PODER: RAYO DORADO [L] ACTIVO",
            fuente_sub,
            (255, 220, 60),
            180,
            34,
        )
      else:
        txt_quest = (
            "QUEST: AMULETO LISTO"
            if tiene_amuleto
            else "QUEST: HABLAR CON NPC [E]"
        )
        col_q = (80, 220, 110) if tiene_amuleto else (240, 200, 80)
        dibujar_texto(txt_quest, fuente_sub, col_q, 180, 34)

      dibujar_texto(
          "Presiona [P] para Pausar", fuente_sub, (200, 200, 200), ANCHO - 360, 34
      )
      dibujar_texto(estado["nombre"], fuente_hud, ORO_PALACIO, ANCHO - 360, 12)
      dibujar_texto(
          estado["historia"], fuente_sub, (215, 215, 215), 20, ALTO - 28
      )

      pygame.display.flip()


if __name__ == "__main__":
  main_juego()
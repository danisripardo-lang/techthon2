"""
Jogo: Dodger simples em Pygame
Arquivo: jogo_dodger.py
Descrição: Controle o jogador (setas ou A/D) para desviar de blocos que caem.
Como jogar: executar `python jogo_dodger.py` (necessita pygame instalado: `pip install pygame`)
Controles:
 - Esquerda/D ou A: mover para a esquerda
 - Direita/D ou D: mover para a direita
 - Espaço: reiniciar quando "Game Over"
 - Esc: sair
"""

import pygame
import random
import sys

# ----- Configurações -----
WIDTH, HEIGHT = 800, 600
FPS = 60
PLAYER_SPEED = 6
ENEMY_MIN_SPEED = 3
ENEMY_MAX_SPEED = 6
ENEMY_SPAWN_RATE = 800  # ms entre spawn (reduz com o tempo)
DIFFICULTY_INCREASE_EVERY = 5000  # ms para aumentar dificuldade

# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PLAYER_COLOR = (50, 200, 50)
ENEMY_COLOR = (200, 50, 50)
BG_COLOR = (30, 30, 40)

# ----- Classes -----
class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, w=60, h=20):
        super().__init__()
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(self.image, PLAYER_COLOR, (0, 0, w, h), border_radius=6)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = PLAYER_SPEED

    def update(self, keys_pressed):
        if keys_pressed[pygame.K_LEFT] or keys_pressed[pygame.K_a]:
            self.rect.x -= self.speed
        if keys_pressed[pygame.K_RIGHT] or keys_pressed[pygame.K_d]:
            self.rect.x += self.speed
        # Mantém dentro da tela
        self.rect.left = max(self.rect.left, 0)
        self.rect.right = min(self.rect.right, WIDTH)


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, size, speed):
        super().__init__()
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(self.image, ENEMY_COLOR, (0, 0, size, size), border_radius=4)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT + 50:
            self.kill()


# ----- Funções auxiliares -----

def draw_text(surface, text, size, x, y, center=True, color=WHITE):
    font = pygame.font.SysFont(None, size)
    txt = font.render(text, True, color)
    rect = txt.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(txt, rect)


# ----- Função principal -----

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dodger - Desvie dos blocos")
    clock = pygame.time.Clock()

    # Sprites
    all_sprites = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    player = Player(WIDTH // 2, HEIGHT - 60)
    all_sprites.add(player)

    # Temporizadores
    spawn_event = pygame.USEREVENT + 1
    pygame.time.set_timer(spawn_event, ENEMY_SPAWN_RATE)

    difficulty_event = pygame.USEREVENT + 2
    pygame.time.set_timer(difficulty_event, DIFFICULTY_INCREASE_EVERY)

    enemy_speed_min = ENEMY_MIN_SPEED
    enemy_speed_max = ENEMY_MAX_SPEED
    spawn_rate = ENEMY_SPAWN_RATE

    score = 0
    running = True
    game_over = False

    # Rastreia tempo para pontuação por sobrevivência
    score_timer = 0

    while running:
        dt = clock.tick(FPS)
        score_timer += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if game_over and event.key == pygame.K_SPACE:
                    # Reiniciar jogo
                    return main()
            elif event.type == spawn_event and not game_over:
                # Spawn de inimigo em posição aleatória
                size = random.randint(20, 70)
                x = random.randint(size // 2, WIDTH - size // 2)
                speed = random.uniform(enemy_speed_min, enemy_speed_max)
                e = Enemy(x, -size, size, speed)
                all_sprites.add(e)
                enemies.add(e)
            elif event.type == difficulty_event and not game_over:
                # Aumenta a dificuldade (mais velocidade e spawn mais rápido)
                enemy_speed_min += 0.4
                enemy_speed_max += 0.6
                spawn_rate = max(150, int(spawn_rate * 0.92))
                pygame.time.set_timer(spawn_event, spawn_rate)

        keys = pygame.key.get_pressed()

        if not game_over:
            # Atualiza sprites
            player.update(keys)
            enemies.update()

            # Colisões
            if pygame.sprite.spritecollideany(player, enemies):
                game_over = True

            # Pontuação: a cada segundo sobrevivido = +1
            if score_timer >= 1000:
                score += 1
                score_timer = 0

        # Desenho
        screen.fill(BG_COLOR)

        all_sprites.draw(screen)

        # HUD
        draw_text(screen, f"Pontos: {score}", 32, 10, 10, center=False)
        draw_text(screen, f"Vel inimigos: {enemy_speed_min:.1f}-{enemy_speed_max:.1f}", 20, 10, 40, center=False)

        if game_over:
            draw_text(screen, "GAME OVER", 72, WIDTH // 2, HEIGHT // 2 - 30)
            draw_text(screen, f"Pontos finais: {score}", 36, WIDTH // 2, HEIGHT // 2 + 20)
            draw_text(screen, "Pressione ESPAÇO para reiniciar ou ESC para sair", 22, WIDTH // 2, HEIGHT // 2 + 70)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()

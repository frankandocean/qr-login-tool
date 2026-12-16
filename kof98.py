import pygame
import sys
import random

pygame.init()

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("拳皇98 - KOF98")
clock = pygame.time.Clock()

class Fighter:
    def __init__(self, x, y, name, color, controls):
        self.x = x
        self.y = y
        self.width = 80
        self.height = 120
        self.name = name
        self.color = color
        self.controls = controls
        
        self.vx = 0
        self.vy = 0
        self.speed = 5
        self.jump_power = -18
        self.gravity = 0.8
        self.ground_y = SCREEN_HEIGHT - 150 - self.height
        self.on_ground = True
        
        self.health = 100
        self.max_health = 100
        self.stunned = 0
        self.attacking = False
        self.attack_frame = 0
        self.attack_cooldown = 0
        self.facing = 1 if x < SCREEN_WIDTH // 2 else -1
        
        self.anim_frame = 0
        self.anim_timer = 0
        self.action = 'idle'
        
        self.hitbox = pygame.Rect(self.x, self.y, self.width, self.height)
        self.attack_box = None

    def update(self, keys, opponent):
        if self.stunned > 0:
            self.stunned -= 1
            self.x += self.vx * 0.5
            self.vx *= 0.9
            return
        
        self.vx = 0
        
        if keys[self.controls['left']]:
            self.vx = -self.speed
            self.facing = -1
        if keys[self.controls['right']]:
            self.vx = self.speed
            self.facing = 1
        
        if keys[self.controls['jump']] and self.on_ground:
            self.vy = self.jump_power
            self.on_ground = False
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        elif keys[self.controls['punch']]:
            self.attack('punch')
        elif keys[self.controls['kick']]:
            self.attack('kick')
        elif keys[self.controls['special']]:
            self.attack('special')
        
        if self.attacking:
            self.attack_frame += 1
            if self.attack_frame >= 20:
                self.attacking = False
                self.attack_frame = 0
                self.attack_box = None
        
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        
        if self.y >= self.ground_y:
            self.y = self.ground_y
            self.vy = 0
            self.on_ground = True
        
        self.x = max(0, min(SCREEN_WIDTH - self.width, self.x))
        
        self.hitbox = pygame.Rect(self.x, self.y, self.width, self.height)
        
        self.anim_timer += 1
        if self.anim_timer >= 8:
            self.anim_timer = 0
            self.anim_frame = (self.anim_frame + 1) % 4

    def attack(self, attack_type):
        self.attacking = True
        self.attack_frame = 0
        self.attack_cooldown = 30 if attack_type == 'special' else 15
        
        attack_width = 60 if attack_type == 'special' else 40
        attack_height = 50
        attack_x = self.x + self.width if self.facing == 1 else self.x - attack_width
        attack_y = self.y + 30
        
        self.attack_box = pygame.Rect(attack_x, attack_y, attack_width, attack_height)
        self.attack_type = attack_type

    def take_damage(self, attack_type):
        damage = {'punch': 8, 'kick': 12, 'special': 20}
        self.health -= damage.get(attack_type, 10)
        self.health = max(0, self.health)
        self.stunned = 20
        self.vx = -self.facing * 5

    def draw(self, screen):
        body_y = self.y
        body_x = self.x
        
        if self.attacking:
            color = YELLOW if self.attack_type == 'special' else RED
        else:
            color = self.color
        
        pygame.draw.rect(screen, color, (body_x + 15, body_y + 40, 50, 60))
        pygame.draw.circle(screen, color, (body_x + 40, body_y + 30), 25)
        
        pygame.draw.circle(screen, WHITE, (body_x + 35, body_y + 25), 5)
        pygame.draw.circle(screen, WHITE, (body_x + 45, body_y + 25), 5)
        pygame.draw.circle(screen, BLACK, (body_x + 36 + self.facing, body_y + 26), 2)
        pygame.draw.circle(screen, BLACK, (body_x + 46 + self.facing, body_y + 26), 2)
        
        leg_offset = 5 if self.vx != 0 else 0
        pygame.draw.rect(screen, color, (body_x + 15, body_y + 100, 18, 20))
        pygame.draw.rect(screen, color, (body_x + 47, body_y + 100, 18, 20))
        
        if self.attacking:
            arm_x = body_x + 65 if self.facing == 1 else body_x - 25
            arm_color = YELLOW if self.attack_type == 'special' else WHITE
            arm_width = 50 if self.attack_type == 'special' else 30
            pygame.draw.rect(screen, arm_color, (arm_x, body_y + 50, arm_width, 15))
            
            if self.attack_box:
                s = pygame.Surface((self.attack_box.width, self.attack_box.height))
                s.set_alpha(100)
                s.fill(RED)
                screen.blit(s, (self.attack_box.x, self.attack_box.y))
        else:
            pygame.draw.rect(screen, color, (body_x, body_y + 45, 15, 35))
            pygame.draw.rect(screen, color, (body_x + 65, body_y + 45, 15, 35))

class Game:
    def __init__(self):
        self.state = 'menu'
        self.winner = None
        
        self.player1 = Fighter(100, SCREEN_HEIGHT - 270, "草薙京", (255, 100, 100), {
            'left': pygame.K_a, 'right': pygame.K_d, 'jump': pygame.K_w,
            'punch': pygame.K_u, 'kick': pygame.K_i, 'special': pygame.K_o
        })
        
        self.player2 = Fighter(SCREEN_WIDTH - 180, SCREEN_HEIGHT - 270, "八神庵", (100, 100, 255), {
            'left': pygame.K_LEFT, 'right': pygame.K_RIGHT, 'jump': pygame.K_UP,
            'punch': pygame.K_j, 'kick': pygame.K_k, 'special': pygame.K_l
        })
        
        self.round_time = 99
        self.round_timer = 0

    def reset(self):
        self.__init__()

    def handle_collisions(self):
        if self.player1.attacking and self.player1.attack_box:
            if self.player1.attack_box.colliderect(self.player2.hitbox) and self.player2.stunned == 0:
                self.player2.take_damage(self.player1.attack_type)
        
        if self.player2.attacking and self.player2.attack_box:
            if self.player2.attack_box.colliderect(self.player1.hitbox) and self.player1.stunned == 0:
                self.player1.take_damage(self.player2.attack_type)

    def update(self, keys):
        if self.state == 'playing':
            self.player1.update(keys, self.player2)
            self.player2.update(keys, self.player1)
            self.handle_collisions()
            
            self.round_timer += 1
            if self.round_timer >= FPS:
                self.round_timer = 0
                self.round_time -= 1
                if self.round_time <= 0:
                    self.round_time = 0
                    self.end_round()
            
            if self.player1.health <= 0:
                self.winner = self.player2.name
                self.state = 'gameover'
            elif self.player2.health <= 0:
                self.winner = self.player1.name
                self.state = 'gameover'

    def end_round(self):
        if self.player1.health > self.player2.health:
            self.winner = self.player1.name
        elif self.player2.health > self.player1.health:
            self.winner = self.player2.name
        else:
            self.winner = "平局"
        self.state = 'gameover'

    def draw_menu(self, screen):
        screen.fill(BLACK)
        
        font_title = pygame.font.Font(None, 100)
        font_sub = pygame.font.Font(None, 50)
        
        title = font_title.render("拳皇98", True, RED)
        subtitle = font_sub.render("The King of Fighters '98", True, YELLOW)
        instruction = font_sub.render("按 SPACE 开始游戏", True, WHITE)
        
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 150))
        screen.blit(subtitle, (SCREEN_WIDTH//2 - subtitle.get_width()//2, 250))
        screen.blit(instruction, (SCREEN_WIDTH//2 - instruction.get_width()//2, 400))
        
        font_small = pygame.font.Font(None, 30)
        controls1 = font_small.render("玩家1: A/D移动 W跳跃 U拳 I脚 O大招", True, (255, 150, 150))
        controls2 = font_small.render("玩家2: ←/→移动 ↑跳跃 J拳 K脚 L大招", True, (150, 150, 255))
        
        screen.blit(controls1, (SCREEN_WIDTH//2 - controls1.get_width()//2, 480))
        screen.blit(controls2, (SCREEN_WIDTH//2 - controls2.get_width()//2, 520))

    def draw_gameover(self, screen):
        screen.fill(BLACK)
        
        font_large = pygame.font.Font(None, 100)
        font_small = pygame.font.Font(None, 50)
        
        text = font_large.render(f"{self.winner} 获胜!", True, YELLOW)
        restart = font_small.render("按 SPACE 重新开始", True, WHITE)
        
        screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, 200))
        screen.blit(restart, (SCREEN_WIDTH//2 - restart.get_width()//2, 350))

    def draw_healthbar(self, screen, x, y, health, max_health, is_player1):
        bar_width = 350
        bar_height = 30
        
        pygame.draw.rect(screen, GRAY, (x, y, bar_width, bar_height))
        
        health_ratio = health / max_health
        health_color = GREEN if health_ratio > 0.5 else YELLOW if health_ratio > 0.25 else RED
        
        if is_player1:
            pygame.draw.rect(screen, health_color, (x, y, bar_width * health_ratio, bar_height))
        else:
            health_width = bar_width * health_ratio
            pygame.draw.rect(screen, health_color, (x + bar_width - health_width, y, health_width, bar_height))
        
        pygame.draw.rect(screen, WHITE, (x, y, bar_width, bar_height), 3)

    def draw(self, screen):
        if self.state == 'menu':
            self.draw_menu(screen)
        elif self.state == 'gameover':
            self.draw_gameover(screen)
        elif self.state == 'playing':
            screen.fill((50, 50, 80))
            
            pygame.draw.rect(screen, (80, 60, 40), (0, SCREEN_HEIGHT - 150, SCREEN_WIDTH, 150))
            pygame.draw.line(screen, (100, 80, 60), (0, SCREEN_HEIGHT - 150), (SCREEN_WIDTH, SCREEN_HEIGHT - 150), 5)
            
            for i in range(0, SCREEN_WIDTH, 100):
                pygame.draw.line(screen, (60, 40, 30), (i, SCREEN_HEIGHT - 150), (i, SCREEN_HEIGHT), 2)
            
            self.draw_healthbar(screen, 30, 30, self.player1.health, self.player1.max_health, True)
            self.draw_healthbar(screen, SCREEN_WIDTH - 380, 30, self.player2.health, self.player2.max_health, False)
            
            font = pygame.font.Font(None, 36)
            name1 = font.render(self.player1.name, True, (255, 150, 150))
            name2 = font.render(self.player2.name, True, (150, 150, 255))
            screen.blit(name1, (30, 70))
            screen.blit(name2, (SCREEN_WIDTH - 30 - name2.get_width(), 70))
            
            timer_font = pygame.font.Font(None, 60)
            timer_text = timer_font.render(str(self.round_time), True, WHITE)
            screen.blit(timer_text, (SCREEN_WIDTH//2 - timer_text.get_width()//2, 25))
            
            self.player1.draw(screen)
            self.player2.draw(screen)

def main():
    game = Game()
    
    running = True
    while running:
        keys = pygame.key.get_pressed()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if game.state == 'menu':
                        game.state = 'playing'
                    elif game.state == 'gameover':
                        game.reset()
                        game.state = 'playing'
        
        game.update(keys)
        game.draw(screen)
        
        pygame.display.flip()
        clock.tick(FPS)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()

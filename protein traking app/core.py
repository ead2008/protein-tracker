import pygame
import sys
import os
import math

pygame.init()

# ---------------- Screen ----------------
WIDTH, HEIGHT = 650, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Protein Tracker")

# ---------------- Colors ----------------
BG_COLOR = (245, 245, 250)
CARD_COLOR = (255, 255, 255)
TEXT_COLOR = (40, 40, 40)
PRIMARY_COLOR = (70, 130, 180)
SECONDARY_COLOR = (34, 139, 34)
ACCENT_COLOR = (220, 20, 60)
SUGGEST_BG = (240, 240, 245)
INPUT_ACTIVE = (100, 149, 237)
INPUT_INACTIVE = (200, 200, 210)

# ---------------- Fonts ----------------
FONT = pygame.font.SysFont("Segoe UI", 26)
SMALL_FONT = pygame.font.SysFont("Segoe UI", 20)
BIG_FONT = pygame.font.SysFont("Segoe UI", 38, bold=True)

# ---------------- Helpers ----------------
def draw_text(text, font, color, surface, x, y):
    txt = font.render(text, True, color)
    surface.blit(txt, (x, y))

def load_foods(filename="foods.txt"):
    foods = {}
    if os.path.exists(filename):
        with open(filename, "r") as f:
            for line in f:
                if "," in line:
                    name, value = line.strip().split(",")
                    foods[name.lower()] = int(value)
    return foods

def save_log(date, protein_taken, protein_goal, filename="protein_log.txt"):
    goal_hit = "Yes" if protein_taken >= protein_goal else "No"
    with open(filename, "a") as f:
        f.write(f"{date},{protein_taken},{goal_hit}\n")

def load_history(filename="protein_log.txt"):
    history = []
    if os.path.exists(filename):
        with open(filename, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) == 3:
                    history.append(parts)
    return history

def calculate_streak(filename="protein_log.txt"):
    if not os.path.exists(filename):
        return 0

    with open(filename, "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    streak = 0
    for line in reversed(lines):
        _, _, goal_hit = line.split(",")
        if goal_hit == "Yes":
            streak += 1
        else:
            break
    return streak

# ---------------- Circular Progress ----------------
def draw_protein_circle(surface, center, radius, taken, goal):

    pygame.draw.circle(surface, (220,220,225), center, radius, 12)

    if goal > 0:
        progress = min(taken / goal, 1)
        start_angle = -math.pi / 2
        end_angle = start_angle + (2 * math.pi * progress)

        rect = pygame.Rect(
            center[0]-radius,
            center[1]-radius,
            radius*2,
            radius*2
        )

        pygame.draw.arc(surface, PRIMARY_COLOR, rect,
                        start_angle, end_angle, 12)

    pygame.draw.circle(surface, CARD_COLOR, center, radius-15)

    text = BIG_FONT.render(f"{taken}/{goal}g", True, TEXT_COLOR)
    surface.blit(
        text,
        (center[0]-text.get_width()//2,
         center[1]-text.get_height()//2)
    )

# ---------------- InputBox ----------------
class InputBox:
    def __init__(self,x,y,w,h,text=''):
        self.rect = pygame.Rect(x,y,w,h)
        self.color = INPUT_INACTIVE
        self.text = text
        self.active = False

    def handle_event(self,event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
            self.color = INPUT_ACTIVE if self.active else INPUT_INACTIVE

        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                txt = self.text
                self.text = ''
                return txt
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                self.text += event.unicode
        return None

    def draw(self,surface):
        pygame.draw.rect(surface,CARD_COLOR,self.rect,border_radius=10)
        pygame.draw.rect(surface,self.color,self.rect,3,border_radius=10)
        draw_text(self.text,FONT,TEXT_COLOR,
                  surface,self.rect.x+10,self.rect.y+5)

# ---------------- Button ----------------
class Button:
    def __init__(self,x,y,w,h,text,color):
        self.rect=pygame.Rect(x,y,w,h)
        self.text=text
        self.color=color
        self.hovered=False

    def draw(self,surface):
        col=tuple(min(255,c+30) for c in self.color) if self.hovered else self.color
        pygame.draw.rect(surface,col,self.rect,border_radius=12)
        txt=FONT.render(self.text,True,(255,255,255))
        surface.blit(txt,(self.rect.x+(self.rect.w-txt.get_width())//2,
                          self.rect.y+(self.rect.h-txt.get_height())//2))

    def is_hovered(self,pos):
        self.hovered=self.rect.collidepoint(pos)

    def is_clicked(self,pos):
        return self.rect.collidepoint(pos)

# ---------------- Suggestions ----------------
def get_suggestions(text,foods,limit=5):
    text=text.lower()
    return [f"{n} ({p}g)" for n,p in foods.items() if text in n][:limit]

def draw_suggestions(surface,suggestions,x,y,w):
    for i,s in enumerate(suggestions):
        rect=pygame.Rect(x,y+i*28,w,28)
        pygame.draw.rect(surface,SUGGEST_BG,rect,border_radius=8)
        draw_text(s,SMALL_FONT,TEXT_COLOR,surface,x+8,y+i*28+4)

# ---------------- Main ----------------
def main():

    clock=pygame.time.Clock()
    foods=load_foods()

    protein_goal=0
    protein_taken=0
    step="goal"
    message=""

    FIRE_ICON=pygame.image.load("fire.png").convert_alpha()
    FIRE_ICON=pygame.transform.smoothscale(FIRE_ICON,(45,25))

    current_streak=calculate_streak()

    goal_box=InputBox(250,120,220,40)
    food_box=InputBox(60,30,300,35)
    date_box=InputBox(200,250,220,40)

    end_button=Button(50,HEIGHT-80,200,50,"End Day",ACCENT_COLOR)
    history_button=Button(400,HEIGHT-80,200,50,"View History",PRIMARY_COLOR)
    back_button=Button(220,HEIGHT-80,200,50,"Back",PRIMARY_COLOR)

    running=True
    while running:

        screen.fill(BG_COLOR)
        mouse_pos=pygame.mouse.get_pos()

        for event in pygame.event.get():

            if event.type==pygame.QUIT:
                running=False

            if step=="goal":
                txt=goal_box.handle_event(event)
                if txt:
                    if txt.isdigit():
                        protein_goal=int(txt)
                        step="logging"
                        message=""
                    else:
                        message="Enter number"

            elif step=="logging":
                txt=food_box.handle_event(event)
                if txt:
                    name=txt.lower()
                    if name in foods:
                        protein_taken+=foods[name]
                        message=f"Added {foods[name]}g from {name}"
                    else:
                        message=f"{name} not found"

            elif step=="endday":
                txt=date_box.handle_event(event)
                if txt:
                    save_log(txt,protein_taken,protein_goal)
                    current_streak=calculate_streak()
                    protein_taken=0
                    protein_goal=0
                    step="goal"

            if event.type==pygame.MOUSEBUTTONDOWN:
                if step=="logging" and end_button.is_clicked(mouse_pos):
                    step="endday"
                if step=="logging" and history_button.is_clicked(mouse_pos):
                    step="history"
                if step=="history" and back_button.is_clicked(mouse_pos):
                    step="logging"

        end_button.is_hovered(mouse_pos)
        history_button.is_hovered(mouse_pos)
        back_button.is_hovered(mouse_pos)

        # ---------------- Draw ----------------
        if step=="goal":
            draw_text("Protein Tracker",BIG_FONT,TEXT_COLOR,screen,200,40)
            draw_text("Enter daily protein goal:",FONT,TEXT_COLOR,screen,200,90)
            goal_box.draw(screen)
            draw_text(message,FONT,ACCENT_COLOR,screen,200,200)

        elif step=="logging":

            # ---- Top Bar Layout ----
            top_y = 20
            search_width = WIDTH - 220

            pygame.draw.rect(screen,CARD_COLOR,(50,top_y,search_width,50),border_radius=15)

            food_box.rect.x=60
            food_box.rect.y=top_y+8
            food_box.rect.w=search_width-20
            food_box.rect.h=35
            food_box.draw(screen)

            streak_x=50+search_width+10

            pygame.draw.rect(screen,CARD_COLOR,(streak_x,top_y,110,50),border_radius=12)
            screen.blit(FIRE_ICON,(streak_x+10,top_y+12))
            draw_text(str(current_streak),FONT,TEXT_COLOR,
                      screen,streak_x+55,top_y+12)

            # ---- Center Circle ----
            draw_protein_circle(
                screen,
                (WIDTH//2,HEIGHT//2),
                120,
                protein_taken,
                protein_goal
            )

            # Suggestions only when active
            suggestions=get_suggestions(food_box.text,foods)
            if suggestions and food_box.active:
                draw_suggestions(
                    screen,
                    suggestions,
                    food_box.rect.x,
                    food_box.rect.y+food_box.rect.h,
                    food_box.rect.w
                )

            draw_text(message,SMALL_FONT,SECONDARY_COLOR,
                      screen,80,HEIGHT-150)

            end_button.draw(screen)
            history_button.draw(screen)

        elif step=="endday":
            draw_text("Enter date (YYYY-MM-DD):",
                      FONT,TEXT_COLOR,screen,150,200)
            date_box.draw(screen)

        elif step=="history":
            draw_text("Protein Log History",BIG_FONT,TEXT_COLOR,screen,170,20)
            history=load_history()
            for i,(date,protein,goal_hit) in enumerate(history[-15:]):
                draw_text(f"{date}: {protein}g (Goal: {goal_hit})",
                          SMALL_FONT,TEXT_COLOR,
                          screen,80,80+i*30)
            back_button.draw(screen)

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()
    sys.exit()

if __name__=="__main__":
    main()

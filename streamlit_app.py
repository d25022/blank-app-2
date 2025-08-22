import streamlit as st
import random
import time

# --- 페이지 설정 ---
st.set_page_config(page_title="무엇이든 잡아요! 북적북적 농장", page_icon="🐷")

# --- 게임 상태 초기화 ---
def initialize_game_state():
    """게임에 필요한 모든 변수를 session_state에 초기화합니다."""
    if 'game_started' not in st.session_state:
        # --- 기본 게임 상태 ---
        st.session_state.game_started = False
        st.session_state.board_size = 4

        st.session_state.current_item = {"type": None, "pos": (-1, -1)}
        st.session_state.background_grid = []

        # --- 플레이어 정보 ---
        st.session_state.caught_pigs = 0
        st.session_state.money = 0
        st.session_state.pig_sell_price = 10

        # --- 아이템 효과 적용 여부 ---
        st.session_state.bomb_shield = False

        # --- 상점 및 인벤토리 ---
        st.session_state.inventory = {}
        st.session_state.shop_items = {
            "쌍둥이 물약 🧪": {"price": 70, "description": "다음 돼지를 잡으면 2마리로 쳐줍니다. (1회용)", "type": "consumable"},
            "튼튼한 우리 🛖": {"price": 200, "description": "폭탄을 눌렀을 때 잃는 돼지 수를 3마리에서 1마리로 줄여줍니다.", "type": "permanent"},
            "족보 있는 돼지 👑": {"price": 400, "description": "돼지 판매 가격을 영구적으로 5원 올립니다.", "type": "upgrade"},
            "명품 돼지 사료 💎": {"price": 750, "description": "돼지 판매 가격을 영구적으로 20원 올립니다!", "type": "upgrade"},
            "황금 돼지 미끼 ✨": {"price": 300, "description": "즉시 돼지 10마리를 잡습니다. (1회용)", "type": "consumable"},
            "전설의 황금 돼지 🏆": {"price": 1500, "description": "이 아이템을 구매하면 게임에서 승리합니다!", "type": "win_item"},
        }

# --- 다음 아이템 및 배경 생성 함수 ---
def spawn_next_item():
    """돼지/폭탄/코인 위치와 배경 이모티콘 그리드를 새로 생성합니다."""
    size = st.session_state.board_size
    # --- 여기가 핵심 변경사항 (코인 추가) ---
    # 아이템 종류를 돼지 65%, 폭탄 20%, 코인 15% 비율로 랜덤하게 선택
    item_type = random.choices(['pig', 'bomb', 'coin'], weights=[65, 20, 15], k=1)[0]
    pos = (random.randint(0, size - 1), random.randint(0, size - 1))
    st.session_state.current_item = {'type': item_type, 'pos': pos}

    background_emojis = ['🌾', '🌿', '🌻', '🌳', '🥕', '🌽', '🍓']
    st.session_state.background_grid = [
        [random.choice(background_emojis) for _ in range(size)] for _ in range(size)
    ]

# 게임 상태 초기화 함수 실행
initialize_game_state()

# --- UI 및 게임 로직 ---
st.title("🐷 무엇이든 잡아요! 북적북적 농장")

if not st.session_state.game_started:
    st.image("https://em-content.zobj.net/source/animated-noto-color-emoji/356/pig_1f416.gif", width=150)
    st.write("농장에 나타나는 모든 것을 클릭해보세요!")
    st.write("🐷 **돼지:** 잡아서 팔 수 있어요!")
    st.write("💣 **폭탄:** 조심하세요! 잡은 돼지를 잃어요!")
    st.write("💰 **코인:** 클릭하면 바로 돈을 얻어요!")
    st.write("🌿 **그 외:** 그냥 농작물이에요...")


    if st.button("농장으로 입장하기", use_container_width=True, type="primary"):
        st.session_state.game_started = True
        spawn_next_item()
        st.rerun()
else:
    # 상단 정보 패널
    st.subheader("내 농장 현황")
    cols_info = st.columns(3)
    cols_info[0].metric("🐖 잡은 돼지", f"{st.session_state.caught_pigs} 마리")
    cols_info[1].metric("💰 보유 돈", f"{st.session_state.money} 원")
    cols_info[2].metric("📈 돼지 값", f"{st.session_state.pig_sell_price} 원")
    st.divider()

    # 돼지 잡기 게임 보드
    st.subheader("여기서 목표물을 찾으세요!")
    with st.container(border=True):
        item_pos = st.session_state.current_item['pos']
        item_type = st.session_state.current_item['type']

        for r in range(st.session_state.board_size):
            cols_game = st.columns(st.session_state.board_size)
            for c in range(st.session_state.board_size):
                # 현재 위치에 목표 아이템(돼지, 폭탄, 코인)이 나타났다면
                if (r, c) == item_pos:
                    if item_type == 'pig': emoji = '🐷'
                    elif item_type == 'bomb': emoji = '💣'
                    else: emoji = '💰' # coin

                    if cols_game[c].button(emoji, key=f"item_{r}_{c}", use_container_width=True):
                        if item_type == 'pig':
                            st.balloons()
                            st.toast("꿀꿀! 잡았다!")
                            if st.session_state.inventory.get("쌍둥이 물약 🧪", 0) > 0:
                                st.session_state.caught_pigs += 2
                                st.session_state.inventory["쌍둥이 물약 🧪"] -= 1
                                st.info("쌍둥이 물약 효과로 돼지 2마리 획득!")
                            else:
                                st.session_state.caught_pigs += 1
                        elif item_type == 'bomb':
                            penalty = 1 if st.session_state.bomb_shield else 3
                            st.session_state.caught_pigs = max(0, st.session_state.caught_pigs - penalty)
                            st.error(f"폭탄 폭발! 돼지를 {penalty}마리 잃었습니다.")
                        else: # coin
                            st.session_state.money += 5
                            st.success("코인을 주웠습니다! (+5원)")
                        
                        spawn_next_item()
                        st.rerun()
                # 아이템이 없는 배경 칸이라면 (이제 클릭 가능!)
                else:
                    background_emoji = st.session_state.background_grid[r][c]
                    if cols_game[c].button(background_emoji, key=f"bg_{r}_{c}", use_container_width=True):
                        st.toast("아무것도 없었다...")
                        spawn_next_item() # 헛스윙해도 다음으로 넘어갑니다!
                        st.rerun()
    
    st.caption("농장 안의 아무거나 클릭해보세요!")
    st.divider()

    # 상점
    with st.expander("🏪 상점 방문하기", expanded=False):
        # 돼지 판매
        st.write("#### 돼지 판매")
        if st.button(f"잡은 돼지 모두 판매 (마리당 {st.session_state.pig_sell_price}원)", disabled=(st.session_state.caught_pigs == 0), use_container_width=True):
            earned_money = st.session_state.caught_pigs * st.session_state.pig_sell_price
            st.session_state.money += earned_money
            st.session_state.caught_pigs = 0
            st.success(f"돼지를 팔아 {earned_money}원을 벌었습니다!")
            time.sleep(1)
            st.rerun()

        st.write("---")
        # 아이템 구매
        st.write("#### 아이템 구매")
        for item_name, item_info in st.session_state.shop_items.items():
            is_permanent_owned = item_info["type"] in ["permanent", "win_item"] and item_name in st.session_state.inventory
            
            item_cols = st.columns([3, 1])
            with item_cols[0]:
                st.write(f"**{item_name}**")
                st.caption(item_info['description'])
            with item_cols[1]:
                if st.button(f"{item_info['price']}원", key=f"buy_{item_name}", disabled=(st.session_state.money < item_info['price'] or is_permanent_owned), use_container_width=True):
                    st.session_state.money -= item_info['price']
                    st.session_state.inventory[item_name] = st.session_state.inventory.get(item_name, 0) + 1
                    st.success(f"'{item_name}' 구매 완료!")

                    if item_name == "황금 돼지 미끼 ✨":
                        st.session_state.caught_pigs += 10; st.info("황금 돼지 10마리가 농장으로 들어왔습니다!"); st.session_state.inventory[item_name] -= 1
                    elif item_name == "족보 있는 돼지 👑": st.session_state.pig_sell_price += 5
                    elif item_name == "명품 돼지 사료 💎": st.session_state.pig_sell_price += 20
                    elif item_name == "튼튼한 우리 🛖": st.session_state.bomb_shield = True
                    elif item_name == "전설의 황금 돼지 🏆":
                        st.balloons(); st.success("축하합니다! 당신은 전설의 황금 돼지를 손에 넣어 최고의 농장주가 되었습니다!"); st.stop()
                    
                
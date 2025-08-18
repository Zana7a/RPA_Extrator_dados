from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
import os

# --- CONFIGURAÇÃO DO DRIVER ---
download_dir = r"(CAMINHO DO PROJETO)"
os.makedirs(download_dir, exist_ok=True)

options = webdriver.ChromeOptions()
prefs = {
    "download.default_directory": download_dir,
    "download.prompt_for_download": False,
    "plugins.always_open_pdf_externally": True
}
options.add_experimental_option("prefs", prefs)

driver = webdriver.Chrome(options=options)
driver.maximize_window()
wait = WebDriverWait(driver, 8)  # TEMPO DE ESPERA DE UM PROCESSO PRO OUTRO
actions = ActionChains(driver)

# --- ABRIR SITE ---
driver.get("#LINKCONFIDENCIAL")

# --- LOGIN ---
grupo = ""
cpf = ""            # COLOCAR OS DADOS DE ENTRADA
senha = ""

wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "input")))
inputs = driver.find_elements(By.TAG_NAME, "input")
inputs[0].send_keys(grupo)
inputs[1].send_keys(cpf)
inputs[2].send_keys(senha)

botao_login = wait.until(EC.element_to_be_clickable((By.ID, "form_login_externo_0")))
botao_login.click()

# --- MENU ---
rel_saude = wait.until(EC.presence_of_element_located((By.XPATH, "//a[contains(text(),'Relatório Saúde')]")))
actions.move_to_element(rel_saude).perform()
time.sleep(0.5)

estatistica = wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Estatística')]")))
actions.move_to_element(estatistica).perform()
time.sleep(0.5)

sinistralidade = wait.until(EC.presence_of_element_located((By.XPATH, "//a[contains(@href, 'sinistralidade')]")))
driver.execute_script("arguments[0].click();", sinistralidade)

# --- POPUP ---
cancelar_botao = wait.until(EC.element_to_be_clickable((By.ID, "btn-Cancelar-confirm")))
cancelar_botao.click()
wait.until(EC.invisibility_of_element_located((By.ID, "modal-confirm")))

# --- SELECIONA GRUPO ---
grupo_contrato = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(),'74821')]")))
grupo_contrato.click()

# --- PEGA LISTA DE IDS DAS SUBFATURAS ---
sub_ids = []
for cb in wait.until(EC.presence_of_all_elements_located((By.XPATH, "//input[@type='checkbox']"))):
    sub_ids.append(cb.get_attribute("id"))

print(f"🔍 {len(sub_ids)} subfaturas encontradas.")

# --- LOOP PARA TODAS AS SUBFATURAS ---
for idx, sub_id in enumerate(sub_ids, start=1):
    print(f"\n--- Processando subfatura {idx} de {len(sub_ids)} ---")

    # 1️⃣ Garantir que apenas a subfatura atual fique marcada no seletor superior
    subfaturas_checkbox = wait.until(EC.presence_of_all_elements_located((By.XPATH, "//input[@type='checkbox']")))
    for cb in subfaturas_checkbox:
        if cb.is_selected():
            driver.execute_script("arguments[0].click();", cb)
    cb_atual = driver.find_element(By.ID, sub_id)
    if not cb_atual.is_selected():
        driver.execute_script("arguments[0].click();", cb_atual)
    print(f"✅ Subfatura {idx} marcada no seletor superior.")

    # 2️⃣ Sempre limpar tabela antes de incluir nova
    try:
        linhas_tabela = driver.find_elements(By.XPATH, "//tr[td[contains(text(),'74821')]]//input[@type='checkbox']")
        if linhas_tabela:
            for cb in linhas_tabela:
                driver.execute_script("arguments[0].click();", cb)
            botao_excluir = wait.until(EC.element_to_be_clickable((By.XPATH, "//*[contains(text(),'Excluir')]")))
            driver.execute_script("arguments[0].click();", botao_excluir)
            wait.until(EC.invisibility_of_element_located((By.XPATH, "//tr[td[contains(text(),'74821')]]")))
            print("🗑 Tabela limpa antes de incluir nova subfatura.")
    except:
        print("ℹ Nenhuma subfatura na tabela antes de incluir.")

    # 3️⃣ Incluir na tabela
    botao_incluir = wait.until(EC.element_to_be_clickable((By.XPATH, "//*[contains(text(),'Incluir')]")))
    driver.execute_script("arguments[0].click();", botao_incluir)

    # 4️⃣ Selecionar linha na tabela
    linha_tabela = wait.until(EC.presence_of_element_located((By.XPATH, "//tr[td[contains(text(),'74821')]]")))
    checkbox_tabela = linha_tabela.find_element(By.XPATH, ".//input[@type='checkbox']")
    if not checkbox_tabela.is_selected():
        driver.execute_script("arguments[0].click();", checkbox_tabela)

    # 5️⃣ Preencher datas
    driver.execute_script("""
        document.getElementById('dataInicio').value = '07/2025';
        document.getElementById('dataFim').value = '07/2025';
    """)

    # 6️⃣ Selecionar formato
    seta_formato = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".formatoRelatorio-multiselect")))
    seta_formato.click()
    label_relatorio_impresso = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//label[@for='ui-multiselect-formatoRelatorio-option-1']"))
    )
    label_relatorio_impresso.click()

    # 7️⃣ Gerar relatório
    botao_gerar = wait.until(EC.element_to_be_clickable((By.ID, "lnkGerarRelatorio")))
    driver.execute_script("arguments[0].click();", botao_gerar)
    print("📄 Relatório gerado.")

    # 8️⃣ Esperar o download terminar
    time.sleep(2)

    # 9️⃣ Excluir da tabela após download
    try:
        checkbox_tabela = wait.until(EC.presence_of_element_located(
            (By.XPATH, "//tr[td[contains(text(),'74821')]]//input[@type='checkbox']")
        ))
        driver.execute_script("arguments[0].click();", checkbox_tabela)
        botao_excluir = wait.until(EC.element_to_be_clickable((By.XPATH, "//*[contains(text(),'Excluir')]")))
        driver.execute_script("arguments[0].click();", botao_excluir)
        wait.until(EC.invisibility_of_element_located((By.XPATH, "//tr[td[contains(text(),'74821')]]")))
        print("🗑 Subfatura removida após download.")
    except:
        print("⚠ Não encontrou subfatura para excluir após download.")

print("🟢 Processo finalizado.")

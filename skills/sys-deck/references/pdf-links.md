# Links clicáveis no PDF

Os links são anotações invisíveis sobre o elemento; abrem no leitor de PDF do desktop e do celular.

| Alvo | URL | Observação |
|---|---|---|
| Site | `https://dominio.com.br/` | abre o navegador |
| Telefone | `tel:+5531999999999` | abre o discador (formato internacional, sem espaços) |
| WhatsApp | `https://wa.me/5531999999999?text=Ol%C3%A1!%20Quero%20um%20or%C3%A7amento.` | mensagem pronta; texto URL-encoded |
| Instagram (perfil) | `https://www.instagram.com/usuario/` | no celular, abre o app |
| Instagram (post/reel) | `https://www.instagram.com/p/CODIGO/` ou `/reel/CODIGO/` | remova parâmetros de rastreio (`?igsh=…`, `?jplx=…`) |
| E-mail | `mailto:contato@dominio.com` | abre o app de e-mail |
| Endereço | `https://www.google.com/maps/search/?api=1&query=Nome%20da%20Empresa%2C%20Rua%2C%20Cidade` | usar o **nome da empresa + endereço** para o Google exibir o Perfil da Empresa; se tiver o link curto do Google Meu Negócio (`maps.app.goo.gl/…`), prefira-o |

**Onde colocar:** rodapé de todos os slides (`.footer-txt` e `.footer-logo` → site); capa (telefone, Instagram, site);
botão de WhatsApp do slide de etapas (`.cta-pill`); cada item do slide de contato (`.ct`); card inteiro de depoimento/case
(`.dep-card`, `.reel`) → link do post. QR codes (`qrcode` + `cv2` para conferir leitura) apontam para o mesmo destino do botão.

**Teste:** `verify_pdf.py` lista cada link por página. Abra no celular e toque em todos.

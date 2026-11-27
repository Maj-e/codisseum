FROM debian:bookworm-slim

ARG PLAYER_USER=iniciado
ARG PLAYER_PASSWORD=delfos

RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server python3 file less nano vim-tiny \
 && rm -rf /var/lib/apt/lists/*

# Propietarios de las vasijas (la Suma Sacerdotisa es la buena)
RUN for u in sacerdotisa sacerdote pitia oraculo guardian peregrino; do useradd -M -s /usr/sbin/nologin "$u"; done \
 && useradd -m -s /bin/bash "$PLAYER_USER" \
 && echo "$PLAYER_USER:$PLAYER_PASSWORD" | chpasswd

COPY generar_grutas.py /opt/generar_grutas.py
RUN python3 /opt/generar_grutas.py /grutas && rm /opt/generar_grutas.py \
 && ln -s /grutas /home/$PLAYER_USER/grutas

COPY motd /etc/motd
COPY sshd_config /etc/ssh/sshd_config
RUN sed -i "s/__PLAYER__/$PLAYER_USER/" /etc/ssh/sshd_config \
 && ssh-keygen -A && mkdir -p /run/sshd \
 && chmod 700 /root

EXPOSE 22
CMD ["sh", "-c", "mkdir -p /run/sshd && exec /usr/sbin/sshd -D -e"]

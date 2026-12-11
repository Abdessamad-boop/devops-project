# Restic + mariadb-dump in één klein image
FROM restic/restic:0.18.0
RUN apk add --no-cache mariadb-client
COPY backup.sh /backup.sh
RUN chmod +x /backup.sh
ENTRYPOINT ["/backup.sh"]

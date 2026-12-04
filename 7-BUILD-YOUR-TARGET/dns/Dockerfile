# Optional CoreDNS image for ACTIVE dns recon (dig ... axfr). Baked in, not mounted.
FROM coredns/coredns:latest
COPY Corefile /etc/coredns/Corefile
COPY db.target.se-lab.test /etc/coredns/db.target.se-lab.test
EXPOSE 5354/tcp 5354/udp
ENTRYPOINT ["/coredns", "-conf", "/etc/coredns/Corefile"]

# FWG Oelde: statische Website plus PHP-Kontaktformular (api/contact.php) in einem Container.
# Für Sliplane: Der Container lauscht auf Port 80, in Sliplane PORT=80 und Health-Check-Pfad / einstellen.
FROM php:8.3-apache

# Standard: Indexierung erlaubt, aber nur auf der endgültigen Domain fwg-oelde.de (siehe docker/apache.conf). Jede andere Adresse bekommt noindex.
# Mit ALLOW_INDEXING=false lässt sich die Indexierung auch dort sperren.
ENV ALLOW_INDEXING=true

RUN a2enmod headers expires deflate rewrite \
 && mv "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini" \
 && printf "expose_php = Off\n" > "$PHP_INI_DIR/conf.d/zz-fwg.ini"

COPY docker/apache.conf /etc/apache2/conf-available/zz-fwg.conf
RUN a2enconf zz-fwg

# Website (siehe .dockerignore: Build-Werkzeuge, Rohdaten und Tests bleiben draußen)
COPY . /var/www/html/
RUN rm -rf /var/www/html/docker /var/www/html/Dockerfile

EXPOSE 80

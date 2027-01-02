# Cambios

Todas las versiones de la integración, la tarjeta y la app. Lo más nuevo, arriba.

## 0.3.111

- **Se ve cuándo cambió el horario y en qué.** En Horario, debajo de la semana: la fecha, qué días u horas cambiaron y si
  se hizo desde la app o Home Assistant, o fuera de ella (por ejemplo, en el teclado del robot). Se enseña 30 días.
- **Guardar el horario con el robot aparcado avisa antes:** al guardarlo deja de estar aparcado y vuelve a salir solo.
- **Receptor sin wifi tras un corte de luz:** la app explica que puede tardar media hora en volver por su cuenta.
- **Aparcado y sin conexión:** la app y la tarjeta decían «sigue con su horario» y prometían un próximo corte aunque el
  robot se hubiera quedado aparcado. Ahora dicen que no saldrá hasta que vuelva a su horario.
- Contenedor de la app: las claves y las suscripciones solo las puede leer quien ejecuta la app.

## 0.3.110

- **Por qué el robot «pedía emparejarse» cada pocos días: encontrado.** Los receptores con ESPHome 2026.10 pierden la
  clave del robot al reconectar. La integración lo detecta y avisa en Reparaciones, en la app y en la tarjeta: hay que
  ponerles la 2026.12 o posterior **antes** de volver a emparejar.
- **Un rechazo ya no acaba borrando la clave.** Si el robot dice que no admite emparejarse, no se insiste en esa misma
  conexión (un corte a medias hacía que el receptor borrase también la clave guardada), y «Conectar ahora» tampoco la borra.

## 0.3.109

- **Órdenes que se perdían.** Con el robot sin conexión, «Pausa», «Base» y las órdenes rápidas podían decir «✓» sin
  haber mandado nada (Home Assistant descarta sin avisar las órdenes a una entidad no disponible). Ahora la app lo dice
  y, si el enlace se acaba de cortar, la integración reconecta antes de mandar.
- Si se corta justo al mandar una orden, se dice que puede haber llegado, en vez de «el robot respondió UNKNOWN_ERROR».
- Volver a poner el PIN en Home Assistant ya no puede borrar el emparejamiento.
- «Esperando el PIN» y «Apagado» se ven en la app y en la tarjeta; antes ponía «En la base» y prometía un próximo corte.
- Landroid: con el modo fiesta puesto no se promete un corte; las horas de fin cuentan la extensión del horario; «Llueve:
  el robot espera» no sale mientras corta; y abriendo la app sin red no se enseña como de ahora un estado viejo.
- Editor del horario: cambiar una hora o un día ya no pierde el foco ni corta lo que se está tecleando.
- El aviso «lleva 40 min sin dar señal» sale una vez por desconexión, no cada 6 horas.
- «Sondear comandos» no quita un sensor que en ese momento no tenía dato, y una orden a medias no vuelve a ocupar el
  robot mientras Home Assistant se está cerrando.

## 0.3.108

- **Al reiniciar Home Assistant se suelta antes el robot.** La integración no cerraba la conexión, el receptor Bluetooth se quedaba enganchado a ella y el robot podía tardar unos 15 minutos en volver.

## 0.3.107

- **Sin conexión, la app y la tarjeta dicen si el Bluetooth llega muy flojo.** Con −85 dBm o peor en la última hora, el aviso da la cifra y propone acercar el receptor a la base. Antes solo se veía en la pestaña Datos.

## 0.3.106

- **En la base, el robot ya no bota.** El temblor iba por reloj y seguía al llegar. Ahora cabecea un poco solo mientras avanza, apoyado en la rueda de atrás, y al parar se queda quieto.
- **Volver a la base, sin apariciones.** Antes encajaba, se esfumaba y volvía a entrar una y otra vez. Ahora cruza el jardín y entra en la base una sola vez, cuando llega de verdad. Al salir da marcha atrás y ahí se queda.
- **Las ruedas giran seguidas, no a saltos,** en los dos robots, y siempre según lo que avanzan.
- **Tocar la base al encajar ya no sacude el dibujo** como si fuera un choque.

## 0.3.105

- **Parado lejos de la base: a qué hora se queda sin batería.** Con el robot en STOP o parado en el jardín, la app calcula la hora con lo que ha gastado de verdad en los últimos 90 minutos. La tarjeta también avisa de que se va quedando sin batería.
- **Corte de Bluetooth: primero, calma.** Los primeros 10 minutos la app solo dice que muchas veces vuelve solo. Después propone desenchufar el receptor 10 segundos, que es lo que más veces lo arregla, en vez de mandar al robot. Justo tras reiniciarse el receptor ya no dice «ningún receptor lo oye: ve a verlo».
- **La tarjeta da los mismos consejos que la app,** en español y en inglés: también al pedir emparejarse propone antes reiniciar el receptor.

## 0.3.104

- **La app avisa si el wifi del receptor Bluetooth es muy flojo.** Con −80 dBm o peor, el receptor se cae y vuelve cada pocos minutos, y parecía culpa del robot. La app llegaba a decir «El receptor está bien» con −88 dBm. Ahora lo dice claro en el aviso de «sin conexión», también al emparejar, y en Datos y Ajustes: hay que acercarlo al router o al punto wifi, sin alejarlo del robot.
- **Landroid sin conexión: los ajustes ya no engañan.** En Ajustes, los interruptores y los botones + y − parecían funcionar, y la orden no salía. Ahora se ven apagados, con el último valor conocido y un aviso arriba.
- **Parado con STOP lejos de la base:** la app dice también que se va quedando sin batería, para no dejarlo ahí horas.
- **Con dos servidores de la app: los nombres y contraseñas antiguos ya se copian al otro.** Un archivo guardado con el formato antiguo no llegaba nunca al segundo servidor, y allí el robot quedaba sin su contraseña propia. Se arregla solo al actualizar los dos.
- **«Pide emparejarse otra vez»: primero lo fácil.** La app decía que no se arregla solo, y a veces sí. Ahora la app y el aviso de Home Assistant proponen reiniciar el receptor antes de ir al robot.
- **Tarjeta: horas y fechas según tu perfil de Home Assistant** (12 o 24 h). En inglés mezclaba «10:00 AM» con «14:00» y la fecha salía al revés («19 Fri»). Al cambiar de idioma, las pestañas de los robots cambian también.

## 0.3.103

- **Emparejar el robot, en dos pasos que no se confunden.** Cuando el robot deja de reconocer al receptor, la app separa lo que se hace **en el teclado del robot** (PIN › Ajustes › Instalación › Bluetooth › Nuevo emparejamiento) de lo que se hace **en la app** justo después: pulsar «Ya está: conectar». Antes iba todo en una frase y parecía que los ajustes eran los de la app.
- **También en la tarjeta:** los dos pasos en líneas aparte y el botón de conectar, grande y arriba.
- En pantallas muy estrechas, la antigüedad de la batería ya no pisa la etiqueta de estado.

## 0.3.102

- **La tarjeta enseña el día.** Una línea con la franja programada de hoy, debajo lo que el robot cortó de verdad (en verde) o los ratos sin conexión (de puntos), y una marca en la hora actual. Sale sola, con el historial de Home Assistant; sin horario ni cortes, no aparece.
- **Los estados se leen enteros.** Con dos robots, los más largos salían cortados: «Fuera del c…», «Parado (ST…», «Volviendo a la…». Ahora la pestaña les deja todo el sitio; la batería sigue arriba a la derecha.
- El lector de pantalla también lee la línea del día.

## 0.3.101

- **El horario enseña lo que hizo de verdad.** Debajo de cada día programado, una línea verde marca las horas en que el robot cortó en los últimos 7 días, y una de puntos, los ratos sin conexión. Se ve de un vistazo si se saltó un día. En la app, pestaña Horario.
- **Un dato viejo ya no parece de ahora.** Sin conexión, la batería sale en gris y con su edad («100 % hace 5 h») en vez de en verde; en la tarjeta, también en gris. La gráfica de batería aclara el tramo sin conexión y lo dice debajo.
- **«Cortado hoy: nada» solo si es seguro.** Si el robot estaba sin conexión justo en su franja, ahora dice «sin datos».

## 0.3.100

- **El robot ya no da saltos al cambiar de estado.** Al pasar de cortar a volver, de atascado a volcado o de un robot a otro, cambiaba de golpe de sitio y de tamaño. Ahora el de antes se desvanece donde estaba y aparece el nuevo. En la app y en la tarjeta.
- **En la tarjeta, el robot llega de verdad a la base.** Al volver se paraba y se esfumaba sin tocarla. Ahora entra rodando desde fuera, frena y encaja, y al salir se va hasta perderse de vista.
- **En la app, al volver ya no aparece de la nada** a medio camino cada vez que se repite la escena.
- Al cambiar de robot en la tarjeta, el nuevo ya no pega un tirón hacia un lado.
- El dibujo del robot volcado se carga antes, para que esté listo si hace falta.

## 0.3.99

- **La hierba ya no tiembla en la tarjeta.** Con el robot cortando, saliendo o volviendo a la base, la vibración del motor movía también el césped. Ahora solo vibra el robot. La app ya lo hacía bien.

## 0.3.98

- **La tarjeta ya no promete un corte que no va a haber.** Con el robot en STOP, averiado, atascado o aparcado a propósito seguía diciendo «Próximo corte». Ahora dice que así no sale, o hasta cuándo está aparcado. Si carga o espera en mitad de su franja, dice hasta qué hora dura. El Landroid, al cortar en su horario, también dice hasta qué hora.
- **Se ve que la orden va en camino.** El botón pulsado late hasta que el robot contesta y no manda dos veces lo mismo. Los demás siguen activos, por si hay que parar.
- **Con mala cobertura, nada se queda roto.** Si un dibujo o los textos de las averías no llegan a la primera, la app y la tarjeta los piden otra vez; antes se quedaban rotos o en inglés hasta recargar.
- La gráfica de batería de la app lleva las horas debajo y la marca del 50 %.
- **Accesibilidad:** en la tarjeta se puede cambiar el nombre con el teclado, y el lector de pantalla dice qué robot está elegido y la batería. En la app dice en qué pestaña se está.
- **Seguridad:** el servicio `send_command`, que manda comandos directos al robot, solo lo pueden usar los administradores de Home Assistant y las automatizaciones.
- Al cambiar de robot en la tarjeta, el jardín ya no desaparece un instante.

## 0.3.97

- **La tarjeta ya no promete lo que no va a pasar.** Con el robot fuera del cable y sin conexión decía «Próximo corte · mañana» y «Se reconecta solo». Ahora dice que así no sale a cortar y qué hacer. También si está boca abajo.
- **Menos datos hacia el móvil.** El servidor de la app solo manda lo que la app usa; antes reenviaba también campos internos de Home Assistant. Cada lectura pesa un 40 % menos.
- **Seguridad del servidor:** las páginas de error llevan las mismas protecciones que el resto, ya no se anuncia qué programa y versión hay detrás y se rechazan antes las peticiones enormes.
- **Accesibilidad:** los interruptores apagados se distinguen bien, los botones de los días y los interruptores se tocan mejor, con teclado se ve dónde se está, el lector de pantalla dice el estado y las averías cuando cambian (y nada con la app bloqueada), y no hay letra de menos de 12 px.
- Sin conexión, en Datos pone «Lo último que se supo» en vez de «Ahora mismo».

## 0.3.96

- **Al volver a la app tras un rato fuera** enseñaba el estado viejo como si fuera «en directo» hasta que contestaba el servidor. Ahora pone «actualizando…» mientras tanto.
- Si una consulta se quedaba a medias al salir de la app, al volver podía tardar hasta 25 segundos en pedir otra. Ahora la corta y pide una nueva al momento.

## 0.3.95

- **Animaciones más ligeras.** Cuando el robot corta o vuelve a la base, el navegador trabaja casi un tercio menos en cada imagen: ahora lo mueve la gráfica, sin recolocar la página. A la vista es igual. En la app y en la tarjeta.

## 0.3.94

- **Cuando el Landroid espera por la lluvia, llueve.** Salía con sol y cielo azul. Ahora el cielo se cubre y caen gotas; si ya no llueve pero espera a que se seque, queda nublado. En la app y en la tarjeta.
- **Parado es parado.** Con STOP, sin conexión o fuera del cable, en la app el robot giraba solo sobre sí mismo.
- **Volviendo a la base en mitad de su franja** decía «Próximo corte: el viernes», aunque aún podía volver a salir ese día. Ahora dice hasta qué hora dura la franja. Y al cargar ya no promete salir si la franja se acaba antes que la carga.
- Los avisos y «en directo» se leen mejor: colores con más contraste.
- La demostración explica con una frase qué pasa en cada situación.

## 0.3.93

- **La animación de patinar en el barro es más natural.** El robot queda metido en el charco, se balancea en vez de temblar, y el barro sale de la rueda de atrás hacia atrás y cae por su peso. Igual en la app y en la tarjeta.

## 0.3.92

- **El emparejamiento Bluetooth ya no se borra solo nunca.** La 0.3.91 aún lo daba por perdido y lo borraba tras 45 minutos de rechazos. Ahora solo se puede sustituir cuando el robot pide emparejarse y alguien pulsa «Conectar ahora» (en la app, «Probar ahora»).

## 0.3.91

- **El emparejamiento Bluetooth ya no se pierde por un corte.** Tras un corte, el robot puede contestar «no autorizado» un rato, y se arregla reiniciando el receptor. Desde la 0.3.73 la integración borraba el emparejamiento a la primera, y entonces había que ir al robot con el PIN. Ahora no lo toca hasta llevar 45 minutos y 15 rechazos seguidos, y hasta entonces tampoco te manda ir.
- Un corte a mitad de la conexión ya no cuenta como rechazo.

## 0.3.90

- **La lista de avisos enseñaba los más viejos, no los últimos.** El robot guarda 50 y el número 0 es el más nuevo; se leían los del final. Ahora salen los 25 últimos, con el de hoy arriba, también en «Último aviso» y en el informe.
- **Landroid: la app dice cuándo no le llegan órdenes.** A veces la nube de Worx corta la conexión con Home Assistant: el robot se ve bien, pero no entra ni «Cortar» ni un cambio de horario. Ahora sale un aviso, el error se entiende y, al volver, la app te dice que ya puedes repetir. La tarjeta también lo explica.
- Los avisos solo se vuelven a leer cuando hay uno nuevo: menos tráfico por Bluetooth.
- El mismo aviso repetido en un minuto sale una vez, con «×5».

## 0.3.89

- **Al cambiar de robot ya no sale un momento el dibujo del otro.** Con el móvil o la red lentos se veía el McCulloch bajo el nombre del Landroid hasta que llegaba el suyo. En la app y en la tarjeta.
- **Móviles pequeños o con la letra grande:** los ajustes del Landroid ya no se salen de la pantalla, y los botones y las horas cortadas caben en su línea.
- El aviso de «pide emparejarse» va en dos pasos y el botón «Probar ahora» se ve sin mover la pantalla.
- **«Ningún receptor oye al robot».** Si está lejos, apagado o sin batería, la app lo dice así, en vez de mandarte a emparejarlo.
- La señal Bluetooth se pone al día cada 10 minutos. Home Assistant solo avisa cuando el anuncio del robot cambia, y podía quedarse con la hora de medio día antes.
- «Pide emparejarse» se recuerda al reiniciar Home Assistant.
- Diario: flechas de día más grandes y centradas. «Carga restante» solo sale si está cargando.

## 0.3.88

- **«Probar ahora»: después de emparejar el robot en su teclado, se conecta en el momento** y dice si ha ido bien, sin esperar al siguiente intento (hasta 90 s). En la app, en la tarjeta y como botón «Conectar ahora» del dispositivo.
- Si el robot pide emparejarse otra vez, sale también en Home Assistant, en Ajustes → Reparaciones, con los pasos. Se quita solo al conectar.
- Cuando el robot no reconocía al receptor, la app decía «está parado, pulsa START», que no lo arreglaba. Ahora dice lo que es, y también si no lo oye ningún receptor o solo uno lejano.

## 0.3.87

- **Con dos receptores Bluetooth, la integración ya no se va al que no toca.** Si el bueno se quedaba sordo un momento, Home Assistant conectaba por el lejano, que no está emparejado, y el robot decía que no. Ahora espera al de siempre 15 minutos antes de probar por otro (o cambia en el acto si el otro lo oye bien).
- **«El robot pide emparejarse otra vez».** Hasta ahora eso y «está lejos o sin batería» se veían igual. La app y la tarjeta lo distinguen y dicen los pasos en el teclado del robot.
- **Emparejar es más rápido:** en cuanto el robot cambia su anuncio, se intenta conectar, sin esperar al siguiente turno (hasta 90 s).

## 0.3.86

Revisión a fondo de la integración, el servidor, los avisos, la app y la tarjeta.

**Integración (Bluetooth)**
- **Pausa y reanudar ya no se dan por hechas sin saberlo.** Si el robot no contesta o dice que no, se mira qué está haciendo y, si no se ha parado, sale el error.
- **Una orden que no consigue conectar en 60 s se descarta y lo dice.** Antes podía salir minutos después, cuando la app ya había dicho que no.
- **Menos desconexiones:** el «mantener vivo» de la conexión anterior podía colarse en la nueva y tirarla, y una conexión a medio abrir se daba por buena.
- Una respuesta que llega tarde ya no se toma por la de otra orden, y un «no» suelto con mala señal ya no pide el PIN otra vez.
- Los datos se guardan en disco cada 5 minutos también con el robot conectado (no se guardaban nunca hasta parar Home Assistant).
- Si se corta la lectura de los avisos, se conservan los que había.
- La señal Bluetooth lleva la hora en que se midió de verdad, y escribe mucho menos en la base de datos.

**Servidor y avisos**
- La contraseña de un robot ya no se puede probar con muchos intentos a la vez ni entrando entre medias con el PIN.
- Un aviso que no pudo salir (internet caído) se vuelve a intentar.
- Al cambiar el PIN o la contraseña, los móviles que tenían la sesión abierta dejan de recibir avisos hasta que vuelvan a entrar.
- Con dos servidores, se ponen al día solos cada media hora.
- Como complemento o en Docker: nombres, contraseñas y avisos sobreviven a un reinicio, y vuelve a avisar de las versiones nuevas.
- Más rápido: página comprimida, sin volver a bajarla si no cambió, y varios móviles comparten la misma lectura de Home Assistant.

**App**
- El diario ya no pierde las salidas que empiezan durante un corte de conexión, y dice cuándo volvió.
- Al cambiar de robot no se mezclan las horas cortadas ni un horario a medio editar.
- Con una orden en camino no se puede mandar otra encima.
- Franja del Landroid que pasa de medianoche: se ve bien y ya no se acorta al abrirla.

**Tarjeta**
- Solo se repinta cuando cambia algo de sus robots (antes, con cada cambio de cualquier cosa de la casa) y no se anima fuera de la vista.
- El día del próximo turno sale bien en la semana del cambio de hora.

## 0.3.85

- **La app y la tarjeta dicen siempre lo mismo.** Se han cruzado más de mil estados posibles y se han corregido los que no cuadraban:
  - Volcado, levantado o con error manda sobre «Parado (STOP)», «Fuera de alcance» y «Sin conexión», en el título, el dibujo, la barra y la tarjeta.
  - Landroid: la tarjeta ya dice «Fuera del cable» cuando cruza una zona prohibida y «Saliendo de la base» al arrancar (ponía «Parado»), y no dice «Cargando» si ya está cortando.
  - McCulloch: «Parado en el jardín» también en el título de la app.
- Nueva comprobación `demo/cruce.py`, que repite ese cruce.

## 0.3.84

- **La contraseña de la app se guarda como huella** (`APP_PASS_HASH`), no a la vista. La saca `python3 server.py --hash`. `APP_PASS` sigue valiendo si no hay huella. Si la huella está mal escrita, la app queda cerrada.
- El límite de intentos fallidos ya no se puede saltar mandando muchos a la vez.

## 0.3.83

- **Si el robot se queda volcado o atascado y luego pierde la conexión, la app y la tarjeta lo siguen diciendo.** Antes ponían solo «Sin conexión» y no se veía que había que ir a por él.

## 0.3.82

- **Con dos receptores Bluetooth, el robot ya no se pierde por culpa del otro.** Si el robot rechazaba a un receptor, la integración borraba el emparejamiento en todos, también en el que funcionaba, y había que ir hasta el robot con el PIN. Ahora solo toca el del receptor rechazado.
- Un corte por mala señal ya no borra el emparejamiento: solo se borra cuando el robot dice que no lo autoriza.
- Menos ruido en el registro de Home Assistant mientras el robot no contesta.

## 0.3.81

- Los avisos de la tarjeta se leen bien también con el tema claro de Home Assistant; el naranja casi no se veía.
- Un estado largo, como «Volviendo a la base», ya no parte la pestaña del robot en dos líneas ni mueve la tarjeta.
- Capturas nuevas en el README, todas con un robot inventado.

## 0.3.80

- Con el robot volcado, atascado, con error, parado con STOP o sin conexión, «Cortar» ya no sale en grande y de color: hay que ir a verlo.
- El aviso repite lo que dice el robot («El robot dice «Levantado»») y qué mirar. El Landroid tiene ahora los mismos consejos que el McCulloch, también los de seguridad con las cuchillas.
- La tarjeta resalta «Pausa» mientras corta, como la app.
- Modo oscuro: el reloj de las franjas y las listas ya no salen negros sobre negro.

## 0.3.79

- Hierba sin saltos: el corte avanza de forma continua, con el borde siempre debajo del robot, y la brisa dobla la hierba con suavidad. Antes se cambiaba de dibujo a tirones.
- Robot volcado de verdad: dibujo nuevo de los dos robots patas arriba, con su panza y sus cuchillas. Antes era la foto de lado puesta del revés.
- Atascado: la mata queda en el morro y nace de la hierba; ya no tapa el robot. El charco de «patinando» tiene su color y su orilla.
- Cada avería se llama igual en todas partes (Atascado, Patinando, Fuera del cable), en la app y en la tarjeta. El Landroid cargando ya no pone «En la base» en la cabecera.
- Carga más rápida: el jardín y el robot salen primero y el resto llega después; 49 dibujos menos.
- Con la escena fuera de la pantalla no se anima nada, para gastar menos batería.
- Iconos de Ajustes con más contraste y sin halos de color sobre el robot.

## 0.3.78

- Tarjeta: mientras corta dice hasta qué hora («Corta hasta las 14:00»), por la franja de ahora o por la orden de «cortar X horas».
- Tarjeta: parado con el botón STOP lo dice claro y apaga las órdenes, que el robot no acepta hasta pulsar START.
- Tarjeta: levantado con avería sale como atascado, igual que en la app, y pide confirmarlo en el robot; antes decía que seguía solo.
- Tarjeta: de noche el robot se oscurece con el jardín y el atasco ya no se tiñe de rojo.
- Integración: si el robot rechaza la conexión una y otra vez, los intentos se espacian de 10 a 90 segundos para no ocupar el Bluetooth ni llenar el registro.
- App: la escena y la cabecera también avisan del STOP, y el aviso de «volcado» ya no sale dos veces.
- App: deja de pedir tres dibujos que no existen.

## 0.3.77

- App y tarjeta: con el robot atascado, la mata de hierba sigue la luz de la escena (de noche salía iluminada como de día).
- App: los avisos de «no acepta la conexión Bluetooth», «parado con STOP» y «aplicando» del Landroid ya no salen partidos en trozos.
- Capturas del README con luz de día.

## 0.3.76

- Robot 3D del McCulloch rehecho a partir de fotos del S800: guardabarros, aro, tapa, llantas, morro con sus contactos y base de carga. Vale para S400, S600 y S800.
- Jardín nuevo: hierba brizna a brizna que se mueve con la brisa, césped segado y sin segar, seto y luz natural; en la app, cielo de día, de atardecer y de noche.
- Animaciones: las ruedas giran lo que el robot avanza de verdad en pantalla, y entra y sale de la base encajando en ella.
- Averías: atascado, levantado, volcado y fuera del cable se dibujan también por el código de la avería, no solo por el sensor.
- Tarjeta: el cielo sigue al sol de Home Assistant (día, atardecer y noche) y, si falla la carga del robot 3D, lo reintenta.
- Quitado el giro con el dedo.
- «Pasar el cable» se puede cambiar (20 a 40 cm) desde Home Assistant y desde la app.
- Botón para poner a cero las horas de cuchillas del McCulloch.
- Caja negra: cada vez que el robot se para por una avería se guarda cómo estaba (batería, inclinación, señal del cable, minutos desde que salió). Sensor «Último incidente» y apartado en Datos; si una avería se repite, Salud lo avisa.
- Privacidad: apartado nuevo en Ajustes que dice qué se guarda y dónde, y botón para borrar los datos de este móvil (avisos, sesión y copia guardada). El informe en PDF ya no lleva el nº de serie entero.
- Seguridad: la app solo ejecuta sus propios scripts (por huella), no sale en buscadores y al bloquear no deja datos a la vista ni guardados.
- App: con «Aparcar» o «Cortar N horas» dice hasta cuándo dura esa orden; antes seguía hablando del horario.
- App: sin servidor, lo guardado ya no sale como «en directo»; y parado con STOP, las órdenes explican qué hacer en vez de fallar.
- App: los ajustes no vuelven atrás mientras el robot contesta, y las franjas del Landroid se bloquean desde que se manda un cambio.
- App: las averías del Landroid se ven también en su icono mirando el otro robot; un corte de conexión ya no cuenta como otra parada.
- App en el móvil: botones más grandes, PIN completo en pantallas bajas y en horizontal, ficha legible en móviles estrechos, todos los datos en castellano y mejor uso con lector de pantalla y teclado.
- Corregido dentro de Home Assistant: al actualizarse, la app borraba también la caché del navegador de HA.
- Corregido: «Pasar el cable» y «Marcha atrás al salir» salían en milímetros con el letrero de centímetros (300 en vez de 30).

## 0.3.75

- App: «Cortar» comprueba que el robot sale de verdad. Si acepta la orden pero a los 4 minutos sigue en la base, lo dice y explica qué mirar; antes ponía «Cortando» sin saberlo.
- App: si caduca la sesión de Cloudflare Access lo dice y pone un botón para entrar; antes se quedaba en «sin conexión» para siempre.
- App: una lectura colgada (al pasar de wifi a datos) ya no congela la pantalla, y distingue si falla el móvil, el servidor o Home Assistant.
- App: con el robot sin conexión, Salud y Datos ya no dan por buenos los últimos valores («sin averías», «reloj en hora»).
- App: abre antes (los dibujos salen de la caché) y también con el servidor caído, con los últimos datos.
- App: al volver a ella se ponen al día las gráficas y el diario, y al cambiar de robot no queda nada del anterior.
- App: qué mirar en más averías (inclinado, volcado, atrapado, sin señal del cable, cuchillas o ruedas bloqueadas...), aviso de franjas que se pisan y lo importante arriba en Salud.
- App: sin red, los botones de nombre, contraseña y avisos dicen qué pasa en vez de no hacer nada.
- Avisos: uno solo por avería (con el robot levantado salían dos y gastaban el tope diario).

## 0.3.74

- Bluetooth: sin conexión, la integración reintenta cada 10 s (antes cada minuto). Tras activar el Bluetooth del robot solo deja emparejar un rato; con reintentos de un minuto se perdía esa ventana y pasaba días sin conectar.

## 0.3.73

- Bluetooth: si el robot rechaza el emparejamiento («Insufficient authorization»; olvidó el que guardaba el receptor tras quedarse sin batería o enganchado), se borra el emparejamiento viejo en los receptores ESP32 y se empareja de nuevo. Antes se quedaba «sin conexión» durante días.
- App: «Cortado hoy» ya no suma días anteriores cuando el robot estuvo sin conexión y no hay historial; pone «sin datos».

## 0.3.72

- Bluetooth: arreglado el fallo `'NoneType' object has no attribute 'disconnect'` que, tras un intento de conexión fallido, tumbaba la actualización y dejaba el robot «sin conexión» (cada ~10 min con la señal floja).
- Órdenes: si el primer intento de conexión falla se repite una vez antes de dar el error; el servidor espera hasta 90 s.
- App: «Hablando con el robot…» se queda a la vista hasta que hay respuesta y a los 8 s explica que con la señal floja tarda; el McCulloch deja mandar órdenes aunque HA lo marque «sin conexión» (se conecta al mandarlas).

## 0.3.71

- Tarjeta: «Fuera de alcance» cuando pierde la señal cortando, igual que la app.
- Jardín: sin la raya fina en la unión con su espejo (app y tarjeta).

## 0.3.70

- Tarjeta de Home Assistant al día con la app: jardín de hierba alta renderizado en Blender que el robot va segando, ruedas que giran, barro y recortes, noche y sin conexión, atascado en la mata, robots y base nuevos.
- El charco de barro se funde con la hierba de los lados (antes acababa en seco en pantallas anchas).

## 0.3.69

- McCulloch: si pierde la señal cortando, la app dice «Fuera de alcance» (no «Sin conexión»).
- Diario: al llegar a la base resume la salida (tiempo fuera, cortado y cortes de señal).
- Aviso al móvil si lleva 40 min sin dar señal desde que salió a cortar.

## 0.3.68

- Sin conexión: la cabecera del robot ya dice «Sin conexión» cuando el último dato tiene más de 3 min, igual que la pantalla (antes seguía poniendo «Cortando»); el jardín de noche sin conexión se ve algo más claro.

## 0.3.67

- Ventanas de la app: entrada solo con fundido (sin salto), hueco fijo para el mensaje y foco sin desplazar.

## v0.3.66 · Revisión de diseño: fuera lo dibujado a mano

#### App
- **Atascado**: la mata de hierba alta se ve ahora de verdad (más grande, más clara y sobre el carril cortado), con el robot metido dentro. Antes se perdía entre la hierba.
- **Recortes de hierba** que saltan al cortar: ahora son recortes renderizados en Blender (antes, cápsulas verdes de CSS).
- Fuera las briznas y flores dibujadas con SVG y la estela de CSS: el jardín de Blender ya trae la hierba y el carril segado.
- **De noche y sin conexión** el jardín se apaga con la escena (antes seguía como a mediodía).
- Sin el halo rojo de CSS en los errores; el estado lo dicen la etiqueta y el pie de la escena.

## v0.3.65 · Ruedas más lentas

#### App
- Las ruedas giran a ritmo de paseo (antes iban demasiado rápido): McCulloch ~23 °/s, Landroid ~29 °/s; al patinar siguen girando deprisa, pero menos.
- Cuando giras el robot con el dedo, se queda en la posición que le has dado 8 s (antes 3 s) antes de volver a lo que esté haciendo.

## v0.3.64 · Pantallas anchas y «Arrancando» del Landroid

#### App
- **Pantallas anchas** (tablet y panel de Home Assistant): el jardín 3D ya no se estira al ancho de la escena, que cortaba al robot y el horizonte. Ahora se centra a la altura de la escena y a los lados se repite su espejo.
- **Landroid**: al arrancar la cabecera decía «Arrancando» pero la tarjeta y la etiqueta decían «Parado». Ahora todo muestra «Saliendo a cortar» mientras arranca.

## v0.3.63 · El jardín 3D también en la base y parado

#### App
- El jardín de Blender (hierba alta con el carril cortado) se ve ahora en **todos** los estados: en la base, volviendo, parado, de noche y sin conexión, en los dos robots. Antes solo salía al cortar, atascarse o patinar y el resto enseñaba el césped antiguo.
- La base de carga vuelve a verse (se quedaba tapada por el jardín nuevo).

## v0.3.62 · Ruedas que giran y barro de verdad

#### App
- **Ruedas que giran**: los dos robots (McCulloch y Landroid) tienen la rueda renderizada en 6 posiciones; giran al cortar, al ir y volver de la base y a lo loco al patinar. En los giros de la esquina se quedan quietas.
- **Barro en 3D**: al patinar, el robot está en un charco con roderas brillantes, terrones y la hierba de alrededor pisada, todo en Blender dentro del mismo jardín. Los grumos que saltan son ahora grumos húmedos renderizados (antes, círculos con degradado).
- Robot algo más pequeño al patinar, para que se vea el charco.

#### Mantenimiento
- `certifi` y la acción `hassfest` al día (Dependabot).

#### Documentación
- Capturas nuevas en el README: cortando en el jardín 3D, patinando en el barro y atascado en hierba alta.

## v0.3.61 · Jardín en 3D: el robot corta la hierba de verdad

#### App
- **Siega en 3D**: el jardín está hecho en Blender con la misma cámara que el robot. Al cortar, el robot deja detrás su carril segado (24 fotogramas con las briznas cortadas de verdad) y, al llegar a la otra esquina, lo cortado vuelve a crecer: la animación va en bucle.
- **Atascado**: el robot queda metido en hierba alta (también de Blender) en vez de un arbusto dibujado; sin barro, que no pintaba nada al estar levantado.
- **Césped**: el suelo es una baldosa de césped renderizada, no un degradado.
- **Diario**: ya no repite estados seguidos iguales ni avisos duplicados en menos de 3 minutos.
- Más grumos de barro al patinar. Todo lo nuevo se guarda para funcionar sin red.

#### Herramientas
- `tools/blender/entorno.py` (césped, hierba alta, campo y fotogramas de siega) y `entorno_web.py` para pasarlos a WebP.

## v0.3.60 · Diario: estado vacío limpio y capturas nuevas

#### App
- **Diario**: cuando un día no tiene movimientos, el texto «Sin movimientos este día» ya no se ve tapado por la línea y el punto de la cronología.

#### Documentación
- El README enseña el Diario y las escenas de error (barro y arbusto) con capturas nuevas.

## v0.3.59 · Diario del día y escenas de error en 3D

#### App
- **Diario** (pestaña Datos): lista del día con las horas a las que salió, volvió a la base, se paró por un error o perdió la conexión, con cuánto tardó tras salir y cuánto duró. Se puede ver hasta 6 días atrás.
- **Escenas de error en el robot 3D**: patinando (grumos de barro que saltan, charco con roderas y barro pegado a la carcasa), atascado y levantado (apoyado sobre un arbusto) y fuera del cable.

## v0.3.58 · Landroid: la base desnivelada, como posible causa

#### App
- **«Fuera del cable» en el Landroid**: el aviso pide mirar dónde está parado (en el jardín, cable o enganchado; sobre la base, falta de contacto de carga). El aviso de «Error al cargar» también pide mirar que la base esté nivelada.

## v0.3.57 · Avisos con pista de qué mirar

#### App
- **Cada error dice qué mirar**: «resbaló» (césped mojado o cuesta blanda), «levantado» (piedra, bordillo o hueco que levanta la carcasa), «sensor de choque delantero» (carcasa que no vuelve sola) y «fuera de la zona de trabajo» en el McCulloch; «fuera del cable perimetral» en el Landroid (cable, empalmes y conector, y que con la batería baja no vuelve solo).

## v0.3.56 · Landroid: errores sin código y botón «Base»

#### App
- **Landroid con «error» sin código**: la nube de Worx a veces pone el robot en error sin decir cuál (2/12: 9 min y se quitó solo). La app ponía «Con error: Sin errores» y ningún aviso; ahora dice «El robot marca error pero no dice cuál», explica que suele quitarse solo y qué mirar si dura.
- **«Base» con el Landroid ya en la base** dice «Se queda en la base hasta su próximo turno», no «Volviendo a la base» (igual que el McCulloch).

## v0.3.55 · Cuando algo falla, la app dice por qué

#### App
- **Cuando una orden falla, la app dice por qué**, con la señal Bluetooth del momento: «el robot recibió la orden pero no arrancó» (UNKNOWN_ERROR), «la orden no llegó: se cortó el Bluetooth» o «está parado (STOP)», en vez del código del robot.
- **Levantado con error ya no dice «sigue solo»**: si el robot está levantado y además tiene un error (por ejemplo la carcasa atascada, que el robot da como «sensor de choque delantero»), la app explica que hay que ponerlo en el césped y confirmarlo en su teclado (STOP, PIN, START).

## v0.3.54 · «Cortar» sale aunque no sea su horario

#### App
- **«Cortar» es ahora una orden forzada de 3 h** (la misma que el botón «3 h»): sale aunque esté fuera de su horario. Antes mandaba «reanudar», que el robot acepta pero solo cumple dentro del horario, así que se quedaba en la base mientras la app decía «Cortando ✓».
- **«Base» con el robot ya en la base** dice «Se queda en la base hasta su próximo turno», no «Volviendo a la base».
- **Sin conexión de verdad**: si el robot lleva más de 3 min sin dar señal, la app ya lo trata como sin conexión (Home Assistant tarda 1-2 min más en marcarlo), en vez de decir «conectado» y aceptar órdenes que no llegaban.
- El aviso de «Parado (STOP)» solo sale con el robot conectado.

## v0.3.53 · Si el robot está parado (STOP), la app lo dice

#### App
- **Robot parado con el botón STOP**: en ese estado el robot rechaza por Bluetooth todo lo que no sea leer datos (horario, modo, ajustes, órdenes) y Home Assistant lo registra como `NOT_ALLOWED`. La app ahora lo explica: en **Inicio** pone «Parado (STOP)» en vez de «En la base, puede salir a cortar» (que era falso), en **Horario** sale un aviso fijo y en **Salud** una línea, todos con «pulsa START en el robot, con su PIN».
- **Mensaje de error en claro**: al guardar el horario o mandar una orden, en vez de «StartTaskTransaction returned NOT_ALLOWED» la app dice que el robot no acepta cambios ahora (parado o con el teclado en uso). Los mensajes largos se quedan en pantalla el tiempo necesario para leerlos.
- La base y el índice del robot 3D cambian de dirección (`?v=3`) para que ningún móvil se quede con una copia dañada guardada.

## v0.3.52 · El informe se guarda en PDF desde el iPhone

#### App
- **«Guardar PDF» del informe funciona en iPhone**: antes el botón llamaba a la impresión del navegador, que iOS no permite en una app web instalada, y no hacía nada. Ahora la app crea el PDF ella misma (con las mismas tablas que ve el informe en pantalla) y lo abre en la hoja de compartir del móvil: Guardar en Archivos, Imprimir, AirDrop... En el ordenador se descarga. El botón «Imprimir» sigue en el ordenador y se oculta en la app instalada del iPhone.
- **El informe respeta la isla y la hora**: su barra de botones ya no queda debajo de la parte de arriba del iPhone, donde no se podía pulsar.
- **En horizontal**, el contenido se aparta de la isla por los lados.

## v0.3.51 · Barra flotante, Datos reordenado y el 3D que se recupera solo

#### App
- **Barra de abajo flotante** (cápsula separada de los bordes): ya no se corta con las esquinas curvas del iPhone ni con la isla en horizontal. Detrás lleva una base del color del fondo, para que lo que se desplaza por debajo no se asome. En el ordenador sigue siendo la barra de arriba.
- **Datos reordenado**: batería de 24 h, lo cortado y las paradas arriba; después actividad, «Ahora mismo» y el uso acumulado; salud del robot, informe y resumen de la semana abajo.
- **Botón de avisos a la derecha** de su fila, como el resto de ajustes: «Activar» y, ya activado, un interruptor (con «Enviar prueba» debajo).
- **El robot 3D se recupera solo**: la app solo lo activa si cargan sus 24 vistas, y si una fallaba (red floja, el servidor reiniciándose un segundo) se quedaba sin 3D hasta cerrar la app y salía la foto de reserva. Ahora reintenta hasta 5 veces sin enseñar nada roto.
- Quitada la franja fija opaca de arriba: en iOS 26 en modo app se sumaba al degradado que pone el propio sistema.
- **Fila «Conexión con el robot»** en el resumen semanal (% del tiempo con respuesta).
- Plantillas del horario con textos cortos (caben dos o tres por fila). Al imprimir el informe ya no sale la base de la barra.
- **Se quita el aviso de «2 h sin conexión»** que apareció en la v0.3.48: no se manda ningún aviso nuevo al móvil (siguen los de siempre: avería, vuelco, levantado, parado y 1 y 3 días sin conexión).

#### Documentación
- Capturas nuevas del README (panel, horario, datos y salud) con el diseño de esta versión.

## v0.3.50 · La señal Bluetooth se recuerda y la API no se cachea

#### Integración
- **«Señal Bluetooth» ya no sale «no disponible»**: con el robot conectado no emite nada que se pueda medir (en la base, nunca), así que el sensor **recuerda el último valor medido y cuándo** (atributo `medido`) y lo conserva al reiniciar Home Assistant. Escucha cada anuncio del robot (fuera de la base o al reconectar) sin abrir ni cerrar ninguna conexión con él.
- Atributos nuevos `peor_24h`, `mejor_24h` y `muestras_24h`: el peor valor es el rincón del jardín donde más se corta, que es lo que sirve para colocar el receptor.

#### App
- **Salud del robot** usa el **peor valor de las últimas 24 h** para avisar de la señal, y dice de cuándo es la última medida cuando el robot lleva rato conectado.
- Las respuestas de la API llevan `Cache-Control: no-store`: ningún dato del robot queda en cachés del navegador, de Cloudflare ni de un proxy.

## v0.3.49 · Datos mejor ordenados y la tarjeta avisa de «aparcado»

#### App
- **Datos en el ordenador**: las tarjetas se reparten entre las dos columnas (antes una quedaba larguísima y la otra casi vacía). En el móvil el orden no cambia.
- **«Receptor reiniciado» y «Sacado de aparcado»** salen en Salud solo si pasó en las últimas 24 h; lo de la semana está en su resumen. Antes salía siempre y repetía lo mismo.
- Plurales bien: «1 vez», «2 veces» (salía «1 veces»).

#### Tarjeta
- **«Aparcado en su horario»**: si el McCulloch está en su horario pero se quedó aparcado (pasa al mandarlo a casa desde su teclado), la tarjeta lo dice en naranja y recuerda el botón «Volver al horario». Antes lo enseñaba como «En la base» sin más.

#### Documentación
- Captura nueva de la Salud del robot y el resumen de la semana en el README.

## v0.3.48 · Señal Bluetooth, resumen de la semana y robot que no se queda aparcado

#### Integración
- **Sensor «Señal Bluetooth»**: con qué fuerza oye el receptor al robot (dBm) y qué receptor es. Sigue disponible aunque el robot no conecte, que es cuando sirve para colocar el receptor.

#### App
- **Salud del robot** enseña la señal Bluetooth (por debajo de −85 dBm avisa de que se cortará a menudo) y lo que se arregló solo: receptor reiniciado y robot sacado de «aparcado», con la hora de la última vez.
- **«Aparcado dentro de su horario»**: si al pararlo y mandarlo a casa desde su teclado se queda aparcado hasta nuevo aviso, la app lo dice y tiene el botón «Volver a su horario».
- **Resumen de la semana**: horas cortadas, paradas por error (cuáles), cortes de conexión de más de 5 min, reinicios del receptor y veces que se sacó de «aparcado».
- **Aviso a las 2 h sin conexión** (además del de 1 día): solo llega si reiniciar el receptor no lo ha arreglado.

#### Consejo
- Dos automatizaciones de HA que completan esto: pulsar «Reiniciar» del receptor a los 5 min sin conexión (máx. cada 30 min) y «Volver a la programación» si a los 2 min de empezar su horario sigue aparcado. Si cada una suma 1 a un contador `counter.<robot>_reinicios_receptor` / `counter.<robot>_vueltas_programacion`, la app lo enseña.

## v0.3.47 · Cada aparato entra a su manera

#### App
- **La pantalla de entrada recuerda cómo entraste la última vez** en ese aparato: el ordenador abre directamente la casilla de la contraseña y el móvil, el teclado del PIN. El enlace de abajo cambia de uno a otro.

#### Consejo
- Si el robot se conecta por un receptor Bluetooth ESPHome y tras perder alcance no vuelve a conectar («Insufficient authorization»), basta con reiniciar el receptor. Una automatización que pulse su botón «Reiniciar» cuando el robot lleve 15 min sin conexión (y el receptor tenga wifi), como mucho una vez por hora, lo deja resuelto sin tocar nada.

## v0.3.46 · Entrada más segura: PIN largo, contraseña y https

#### App
- **Contraseña aparte del PIN** (`APP_PASS`, 8 caracteres o más): en la pantalla de bloqueo, «Entrar con contraseña». El gestor de contraseñas del navegador la puede guardar. Cambiarla cierra todas las sesiones, igual que el PIN.
- **Los fallos de un extraño ya no os dejan fuera**: con un PIN de 6 cifras o más, solo se bloquea a quien falla (5 fallos en 5 min, 30 en un día). Con 4 cifras sigue el límite para todos, porque si no se podría adivinar.
- **Siempre por https**: quien entra por http desde internet pasa a https, y la cabecera HSTS hace que el navegador no vuelva a probar http.
- **Sesiones de 30 días** (antes 180): un móvil perdido no queda dentro medio año.

## v0.3.45 · Lo cortado sin conexión, Cortar que no falla y textos claros

#### App
- **Lo cortado con el robot sin conexión** sale del contador de horas de corte del propio robot, que sube aunque nadie lo vea: «Cortado hoy ≈ 1:47 h». El «≈» indica que se sabe cuánto, no a qué hora.
- **«sin datos» en vez de «nada»** cuando hay historial de menos de la mitad del tiempo y no hay contador.
- **Botón Cortar**: el McCulloch rechaza a veces la orden estando en la base dentro de su horario (`StartTrigger: UNKNOWN_ERROR`); la app prueba entonces «cortar 1 h», que sí acepta.
- **En la base dentro de su horario** dice por qué no sale: «Descansa: SensorControl ve que el césped no lo necesita» o «Puede salir a cortar hasta las 17:30» (antes, «En su franja, hasta las 17:30»).

#### Servidor
- `/api/historial?e=contador`: historial de las horas de corte del McCulloch.

## v0.3.44 · Receptor Bluetooth a la vista

#### App
- **Se sabe qué falla cuando el robot no responde**: el receptor Bluetooth (ESP32) sin wifi, o el receptor bien y el robot lejos o sin batería. El aviso, «Salud del robot», el informe y la ficha del robot enseñan su señal wifi y cuánto lleva encendido.
- **Último contacto** con el robot en el aviso de sin conexión y en «Salud del robot» («hace 2 h»).

#### Servidor
- Nueva opción `PROXY_PREFIX`: deja leer los sensores del receptor (solo `sensor` y `binary_sensor`, nunca órdenes) y solo si el McCulloch está desbloqueado en ese móvil. Prueba nueva.

## v0.3.43 · Salud del robot e informe

- Datos: tarjeta «Salud del robot» con avisos automáticos (modo garaje, reloj desfasado, ciclos de carga, tiempo buscando la base, cuchillas a cero, avería, base sin cargar).
- Botón «Informe»: resumen imprimible con todos los datos; se guarda como PDF desde el propio móvil.

## v0.3.42 · «Reducir movimiento» también en el temblor del PIN

#### App
- **El temblor de la pantalla de PIN respeta «reducir movimiento»**: en la v0.3.41 la regla estaba escrita antes que la animación y perdía. Comprobado en un navegador real con la preferencia activada: pestañas, hoja inferior, robot y PIN ya no se animan.

## v0.3.41 · Animaciones: sin saltos y respetando «reducir movimiento»

#### App
- **El robot ya no salta de lado al chocar**: había dos animaciones con el mismo nombre (`shake`) y la del PIN pisaba a la del robot, que se movía medio ancho en vez de temblar. Ahora cada una tiene la suya.
- **«Reducir movimiento» ahora sí se respeta al cambiar de pestaña**: una segunda animación de entrada (`fade`) ganaba a la regla y la pestaña seguía deslizándose. Se queda una sola, y la regla cubre también el cambio de robot, la hoja inferior y el temblor del PIN.
- Quitada una animación que no usaba nada.

## v0.3.40 · La tarjeta en columnas estrechas

#### Tarjeta
- **Columnas estrechas** (paneles de varias columnas, móvil en horizontal, vista de sección pequeña): con menos de ~340 px los dos robots de la barra se apilan uno encima de otro (antes se partían los nombres a mitad de palabra: «McCul·loch»), y con menos de ~300 px las tres órdenes pierden el icono y el margen (antes «Base» se salía de la tarjeta). Probado a 240, 300 y 700 px de ancho.

#### Código
- Comentario en `entity.py` que explica por qué los nombres de las entidades van en español fijo (de ellos sale el id del que dependen la app, la tarjeta y los avisos).

## v0.3.39 · La tarjeta de Home Assistant dice lo mismo que la app

_Revisión de la tarjeta: textos, estados y diagnósticos._

#### Tarjeta
- **Mismo vocabulario que la app**: «Con error» (no «Avería»), «Sin conexión» (no «Fuera de alcance») y el botón «Base» (no «A la base»).
- **Diagnósticos que el robot no da como error**, igual que la app: el Landroid **«Error al cargar»** (en la base sin cargar; «falta el cable» estando ahí es que no hace contacto) y **«Parado por atasco»** (parado fuera de la base sin ningún error), y el McCulloch **«Parado en el jardín»**, con qué hacer en cada caso. Los dos últimos salen en ámbar, no en rojo.
- **Qué hacer**, no solo qué pasa: «Levantado. Déjalo en el césped y sigue solo», «Volcado. Dale la vuelta y confírmalo en el robot», y tras cada error concreto cómo confirmarlo.
- **Sin conexión**: el robot conectado pero sin leer aún el estado (`unknown`) también cuenta como sin conexión; si «Última conexión» no tiene dato sale al menos «Último dato: hace 5 horas»; y el aviso del McCulloch dice que puede estar lejos **o sin batería**.
- **Idiomas**: con Home Assistant en gallego, catalán o euskera la tarjeta sale en español (antes, en inglés).
- Accesibilidad: el aviso se anuncia a los lectores de pantalla (`role="status"`).

#### Repo
- Un test comprueba que los textos de la tarjeta en español y en inglés tienen las mismas claves y que están todos los estados.
- README: la tarjeta cuenta lo que hace ahora, y capturas nuevas (con una imagen de los diagnósticos).
- Revisado el historial completo del repo (63 commits): sin datos personales ni secretos.

## v0.3.38 · Textos coherentes, avisos informativos fuera de «Avería» y una plantilla de HA que no funcionaba

_Revisión de textos y de la tarjeta, las traducciones y la plantilla de avisos de Home Assistant._

#### App
- **«Con error» en vez de «Avería»** como estado del robot (un Landroid fuera del cable no está averiado), con el error concreto debajo. En Datos, «Error» / «Sin errores» igual en los dos robots.
- **«Base»** en todos los textos (algunos decían «A la base», que no es lo que pone el botón).
- **Con lluvia y en la base**: «Llueve: espera a que se seque» (decía «En su franja, hasta las 14:00», como si fuera a cortar).
- **McCulloch levantado o volcado**: la cabecera dice lo mismo que la pantalla (decía «Parado en el jardín»).
- **McCulloch sin conexión**: «Se reconecta solo cuando vuelva a responder» (puede ser que esté sin batería, no solo lejos del receptor).
- **Datos**: la señal Wi-Fi del Landroid con su calidad («−77 dBm · débil») y «Orden manual» en castellano (salía `forcedpark`).

#### Integración y tarjeta
- **Los avisos informativos del robot** (ajustes restaurados, calibración del cable hecha, cambio de conexión) **ya no encienden «Avería»**: ponían la tarjeta en rojo y mandaban un aviso por algo que no es un fallo.
- **Tarjeta**: un robot apagado, esperando PIN o parado en el jardín ya no sale como «En pausa».
- **Alta del robot**: se puede escribir la MAC aunque se vea otro robot (el desplegable cerrado lo impedía, y el propio texto decía «si no sale, escribe la MAC»).
- **Traducciones**: `en.json` tenía la configuración y los servicios a medias en español («Emparejar», «Comando», «Parámetros»); corregido, y `es.json` dice «pulsa Enviar». Hay un test que exige las mismas claves en `es.json`, `en.json` y `strings.json`.

#### Plantilla de Home Assistant
- **«Lleva días sin conexión» no se disparaba nunca**: un disparador de plantilla solo ve `trigger_variables`, no `variables`. Arreglado. Además, el aviso de avería sale con el texto en español (antes `wheel motor blocked left`) y no falla si «Última conexión» aún está en `unknown`.

#### Repo
- README: son 161 códigos de error, no 160.

## v0.3.37 · Los avisos abren su robot

#### Avisos al móvil
- **Al tocar un aviso se abre la app en el robot del aviso**, no en el que se estuviera mirando: con la app cerrada (`?r=<robot>`) y con la app ya abierta (el service worker le dice cuál). Un robot desconocido se ignora.

#### Repo
- README al día: avisos (abren su robot, «no carga», sin repetir al cambiar de servidor), horario con franjas que pasan de medianoche, horas de la semana en horas y minutos y tres problemas típicos nuevos (McCulloch sin batería por no cargar, «Error al cargar» del Landroid y horas a 0 si el *recorder* de HA no guarda esas entidades).
- Revisión del repo: sin archivos sobrantes, sin secretos ni IPs privadas, finales de línea correctos.

#### Comprobado
- Recorrido de las 4 pestañas de los dos robots en 4 anchos (320, 390, 768 y 1280 px) sin desbordes, en modo oscuro, y 50 controles pulsados sin ningún error de JavaScript.

## v0.3.36 · Franjas que cruzan la medianoche, órdenes de otras webs y app sin red

#### App
- **Franjas que pasan de medianoche** (por ejemplo 22:00 + 4 h, puestas desde el teclado del robot): la pantalla principal decía «hasta las 24:00» y a las 00:30 ya no las veía en marcha; las barras del día y de la semana las cortaban a las 24:00; y el editor las enseñaba hasta las 24:00, de modo que **al guardar cualquier otro cambio se acortaban sin avisar**. Ahora el tramo sigue en el día siguiente en la barra del día y en la semana, «Ahora» dice «Hasta las 02:00», y el editor la enseña **partida en dos franjas** (hasta las 24:00 y desde las 00:00 del día siguiente) con un aviso, de forma que guardar no pierde nada. Si por eso pasan de 15 franjas, lo dice.
- **Abrir la app sin red** ya no salta al McCulloch cuando se miraba el Landroid: la lista de robots se guarda en el móvil y se usa si no llega, y sin lista se respeta el robot que se veía.

#### Servidor
- **Una página web ajena ya no puede dar órdenes con la sesión del móvil** (ni, sin PIN, desde cualquier equipo de la red): se rechazan los POST que vienen de otro origen (cabecera `Sec-Fetch-Site`) y, en navegadores sin ella, los que no son `application/json`. La propia app y las copias firmadas entre las dos Pis no se ven afectadas.

## v0.3.35 · Pasada de fallos: historial, avisos y capturas nuevas

_Revisión completa del servidor, los avisos y la app._

#### App
- **No se cuentan horas «cortando» con el McCulloch sin conexión**: su sensor de actividad guarda el último valor, y si se quedaba sin batería a medio cortar seguía sumando hasta que volviera. El servidor recorta esos tramos.
- **Un fallo de Home Assistant ya no se pinta como «nada cortado»**: las gráficas se quedan como estaban.
- **«Error al cargar» solo si HA dice que no carga**: un «cargando» sin dato ya no lo dispara.
- **Con un solo robot se puede abrir «Mis robots»** (cambiarle el nombre, ponerle contraseña): antes no se abría.
- Franja del Landroid **hasta medianoche**: al cambiarla, la hora de fin salía vacía y no dejaba guardar.
- **«Última lectura»** usa el último contacto con el robot (antes, la fecha de la batería: 6 h al 100 % era «hace 6 h»).
- Al **cambiar de robot** no se quedan a la vista las gráficas ni «Cortado en 7 días» del anterior.
- McCulloch conectado pero sin leer aún el estado: «Sin conexión» en toda la pantalla (la escena decía «Parado» con los botones activos).
- Horas justas como «24 h» (no «24:00 h»).

#### Avisos al móvil
- **Sin duplicados al cambiar de Pi**: la que está de reserva apunta también cada aviso, así que al tomar el relevo no repite el «lleva 1 día sin conexión» ni se salta el tope diario.
- **Una avería distinta ya no se calla** por las 6 h de espera de la anterior (la espera va por avería).
- **Una avería vieja del McCulloch no se repite** cada 6 h mientras está sin conexión.
- El «último contacto» no se pierde si el sensor pasa un momento a «no disponible» (se quedaba sin aviso de sin conexión y de vuelta).

#### Servidor
- Respuestas de error de HA en texto plano, un cuerpo de login que no es un objeto o un número desbordado ya no dan un error 500.

#### Repo
- **Capturas del README al día** (pantalla principal, Landroid, bloqueo y tarjetas) y dos nuevas: **Horario** y **Datos**.

## v0.3.34 · Horas como en un reloj y un solo «Sin conexión»

#### App
- **Duraciones en horas y minutos**: «5:20 h» y «45 min» en lugar de «5,3 h» y «0,7 h» (cifras de arriba, leyenda de 24 h y gráfica de 7 días). Sin nada cortado dice «nada».
- **El estado ya no se repite**: con el robot sin conexión, la píldora de arriba se quita (la escena, «Ahora» y la cabecera ya lo dicen) y se usa la misma palabra en todo: «Sin conexión» (antes mezclaba «Fuera de alcance»). La píldora sigue saliendo si lo que falla es el servidor.
- **Órdenes rápidas apagadas sin conexión**, como Cortar/Pausa/Base; al tocarlas lo explica en vez de mandar una orden que no llega.
- **Paradas por error**: «levantado» o «volcado» de menos de 5 minutos no cuentan (es alguien que lo coge para recolocarlo).
- La leyenda de 24 h no enseña estados de menos de un minuto.

## v0.3.33 · La semana trae los 7 días (y datos que ya no mienten sin conexión)

_La gráfica de 7 días solo recibía el primer día: Home Assistant corta en «inicio + 1 día» si no se le pide hasta ahora. El último estado de ese día se estiraba hasta hoy: 6 días «cortando» daban más de 100 h, o 0 h si era «en la base». Lo mismo con las paradas por error._

#### App
- **Cortado y paradas de 7 días** con la semana entera (el servidor pide a HA hasta ahora).
- **«Cortado hoy»** cuenta el día de hoy, como la barra «hoy» de la gráfica, no las últimas 24 h (a las 00:05 contaba lo de ayer).
- **Sin conexión, «Ahora mismo» ya no pone «no» ni «ninguna»**: no hay dato y no se pinta; sale «Sin conexión».
- «Uso acumulado» vacío avisa de que se verá al conectar.
- **«Todos los datos»**: «—» cuando no hay dato (antes «unavailable %»), sí/no en vez de on/off, el estado del cortacésped en castellano, fechas legibles y cifras redondeadas («524,6 h», no «524.583333333333 h»).
- Aviso del McCulloch sin conexión: puede estar lejos del receptor **o sin batería**, no solo lejos.
- Cabecera de la gráfica semanal en una línea («3,1 de 25 h»).

#### Avisos al móvil
- Landroid en la base con «falta el cable»: el aviso dice que **no carga** y que limpies los contactos, como la app, en vez de mandarte a revisar el cable.

## v0.3.32 · Las horas de la semana ya no se confunden con las de cuchillas

_En la fila de cifras de la pantalla principal salía «Cuchillas 113 h» junto a «En 7 días 0 h», y se leía como si la semana hubiera sumado más de 100 horas._

#### App
- La fila de arriba enseña solo lo cortado: **«Cortado hoy»** y **«Cortado en 7 días»**. Las horas de cuchillas desde el último cambio siguen en Datos.

## v0.3.31 · «Parado por atasco»

_«Parado sin aviso» no decía lo que casi siempre es: el robot atascado._

#### App
- **«Parado por atasco»** sustituye a «Parado sin aviso» (etiqueta, escena y aviso): si el Landroid lleva más de 3 minutos parado fuera de la base y sin ningún error, lo más probable es que esté atascado, y así lo dice. También puede estar levantado o no ver el cable.

## v0.3.30 · Landroid: ya no disimula los fallos de carga ni las paradas sin error

_Con el Landroid, la app daba por «aparcado» o «en la base» cosas que eran fallos, y mostraba «falta el cable» cuando lo que pasaba era que no cargaba._

#### App
- **«Error al cargar»:** si el robot está en la base y no carga (o llegó y dice «falta el cable» sin cargar), la etiqueta, el aviso y la escena lo dicen, con qué revisar: colocarlo recto, limpiar los contactos de la base y del robot, y mirar que la base tenga luz. Antes salía «En la base» o «Falta el cable perimetral».
- **«Parado sin aviso»:** si lleva más de 3 minutos parado fuera de la base y sin ningún error, avisa de que puede estar atascado, levantado o sin ver el cable. Antes salía «Parado» como si fuera normal. Los «parado» de segundos al llegar a la base no avisan.
- **«Salió de la zona permitida»:** nuevo aviso cuando el robot cruza una zona de Off Limits.
- **Todos los textos de error de Worx** en español (carga, base inalcanzable, pendiente, temperatura de batería, bloqueo con PIN, etc.), no solo los más comunes. También los estados «Parado» y «Arrancando».
- **Paradas por error:** los rebotes de segundos (en la base salta de error a «sin error» varias veces seguidas) cuentan como una sola parada.

## v0.3.29 · Paradas por error y aviso de «sin conexión» útil

_Para saber si un cambio (ruedas, potencia, cable) mejora algo hacía falta ver las paradas día a día, y el aviso de «sin conexión» no decía qué hacer._

#### App
- **Datos → «Paradas por error · 7 días»:** una gráfica con las veces que el robot ha pasado a un error cada día (fuera del cable, atrapado…), el total y los errores más repetidos. Cuenta paradas, no el tiempo que duran, y vale para los dos robots.
- **Landroid sin conexión:** el aviso dice desde cuándo, el último error y qué hacer («pulsa START en el propio robot»), porque la nube de Worx no puede despertar a un robot dormido.
- **Botones:** al pulsar Cortar, Pausa, A la base y los chips se hunden un poco (se desactiva con «reducir movimiento»).

#### Panel
- `/api/historial` admite `e=errores` (historial del sensor de error del robot).

## v0.3.28 · El tiempo cortado es el cortado, no el programado

_Debajo del robot ponía «Semana 25 h» y parecía lo que había cortado, pero eran las horas programadas._

#### App
- **«Cortado hoy» y «En 7 días»:** debajo de la escena se ve lo que el robot ha cortado de verdad, hoy y en los últimos 7 días, sacado de su actividad. Antes ponía «Semana 25 h», que eran las horas del horario.
- **Lo programado, con su nombre:** en Horario el título pasa de «Semana» a «Programado» («25 h a la semana»), y en Datos, bajo «Cortado por día», se ve lo cortado junto a lo programado («6,5 h cortadas · 25 h programadas»).

## v0.3.27 · Ajustes rediseñado

_La pestaña Ajustes era una columna de tarjetas iguales, con mucho texto y cuadros para escribir números._

#### App
- **Ajustes en grupos con icono:** cada ajuste es una fila con su icono y, a la derecha, un interruptor, un **+/−** o una lista. En el Landroid: «Cortar» (modo fiesta, zona, espera tras la lluvia, extensión del horario, fuerza de las ruedas) y «Seguridad y sistema».
- **El +/− cambia el número al instante** y manda una sola orden al robot cuando se deja de pulsar, en vez de una por cada toque.
- **Lo delicado, plegado en «Avanzado»:** poner contadores a cero (cuchillas y batería nuevas, ahora en rojo suave y con confirmación), el reloj del McCulloch, y instalar la app o bloquearla con PIN.
- **«Avisos» más corto:** una fila con su botón y la explicación larga plegada en «¿Qué avisa exactamente?».
- Sin conexión, cada ajuste sale apagado con «se sabrá al conectar» en vez de «Sin ajustes disponibles».

## v0.3.26 · Icono nuevo y un ajuste menos que pisaba el horario

_El icono era un dibujo plano con los colores de McCulloch y confundía con el otro robot; el «Horario automático» del Landroid podía sustituir el horario puesto a mano._

#### App
- **Icono nuevo, renderizado en 3D:** un cortacésped robot genérico (perla, cristal oscuro y un aro de luz verde) sobre fondo verde, sin marca ni colores de ningún fabricante. Vale para la pantalla de inicio, el icono maskable, las notificaciones y la imagen de respaldo del robot.
- **Quitado «Horario automático» de los ajustes del Landroid:** al activarlo, Worx calculaba el horario y sustituía el que se había puesto a mano, y sus opciones (césped, suelo, impulso) no se pueden poner desde la app.

## v0.3.25 · Cabecera con los robots en avatares y «Cargando» limpio

_La franja de arriba con dos robots y la etiqueta «Cargando» con su barrita pegada se veían mal en el móvil._

#### App
- **Con dos o más robots, arriba van como avatares redondos** (su foto, el estado en el puntito y un aro de su color en el que se ve), y al lado el nombre y estado del robot elegido. Sustituye a la franja con un bloque de color macizo. Tocar cambia de robot y mantener pulsado le cambia el nombre, como antes. Con un solo robot no cambia nada.
- **«Cargando» sin barrita pegada:** la barra de carga del centro se pisaba con la etiqueta. Ahora la carga se ve dentro del icono de la pila de la derecha, que se llena en azul con un brillo que avanza.
- La etiqueta de estado ya no lleva el borde de color que, en una píldora redonda, se veía como una media luna torcida (también en la tarjeta de Home Assistant).
- **Móviles estrechos (iPhone SE):** avatares algo más pequeños y la conexión solo con su puntito, para que el nombre del robot no se parta letra a letra.


## v0.3.24 · Auditoría de seguridad: sesiones, CI y Docker

_Revisión a raíz de php2shell (CVE-2026-109618/109619): el proyecto no usa PHP, pero salieron cuatro puntos a reforzar._

#### Panel
- **Cerrar sesión ahora cierra también los robots desbloqueados en ese móvil.** Antes la contraseña de un robot (p. ej. el Landroid) seguía abierta 180 días aunque se saliera y volviera a entrar. Prueba nueva.
- **Docker suelto:** el puerto solo escucha en el propio equipo (`127.0.0.1:8106`), pensado para ir detrás de un túnel o proxy. El ejemplo de configuración pide PIN siempre que el panel se vea desde la red: sin PIN, cualquiera de la wifi podía mandar órdenes al robot.
- Imagen base fijada a Alpine 3.22 (antes `latest`, cada compilación podía traer una base distinta).

#### Repositorio
- El token de la CI solo puede leer, y las acciones de GitHub van fijadas a un commit concreto: una acción de terceros comprometida ya no puede escribir en el repo.


## v0.3.23 · Seguridad del panel: aiohttp y certifi al día

_El 19 y 20/10/2026 se publicaron 9 vulnerabilidades en dos paquetes del panel (una crítica y tres altas)._

#### Panel (Raspberry, Docker y complemento de HA)
- **certifi 2026.10.19 (crítica):** la versión anterior incluía certificados raíz emSign con claves intermedias comprometidas.
- **aiohttp 3.14.4 (8 avisos, 3 altos):** servidor sin tiempo límite para las cabeceras, agotamiento de memoria y de descriptores, contrabando de peticiones y cookies.
- `robot_panel/requirements.txt` con esas versiones mínimas. La imagen Docker ya no usa el aiohttp de Alpine, que se quedaba atrás.
- **Docker suelto: las claves ya no se pierden.** `docker-compose.yml` guarda `/data`: antes, cada `up --build` regeneraba la clave de sesión y la de avisos, y se perdían los móviles suscritos y las contraseñas de los robots. El contenedor corre además sin privilegios extra (`no-new-privileges`, sin capacidades).

#### Repositorio
- La CI revisa con pip-audit los paquetes del panel en cada cambio y cada lunes, Dependabot propone las versiones nuevas cada semana y las alertas de seguridad de GitHub están activadas.


## v0.3.22 · La app abre sin red y recupera la conexión sola

_Con el móvil sin cobertura la app se quedaba en blanco y tardaba hasta 5 s en reaccionar al volver la red._

#### App
- **Abre sin red con lo último que se supo.** Guarda la última lectura en el móvil: sin conexión muestra los datos con su hora («sin conexión · datos hace 12 min»), con las órdenes apagadas. Se borra al cerrar sesión.
- **Vuelve a conectar al instante:** al recuperar la red o volver a la app se lee de inmediato, sin esperar al reloj de 5 s.
- **Las animaciones de los dos robots se guardan al instalar** (48 vistas, ~1,2 MB), así que también se ven sin red aunque ese robot no se hubiera mirado antes.


## v0.3.21 · Ajustes y avisos más a prueba de cortes

_Revisión del repo y de las dos Raspberry: tres fallos pequeños que solo se veían cuando algo se cortaba._

#### Integración
- **Los interruptores (ECO, heladas, garaje…) ya dan un mensaje claro si Bluetooth se corta** al cambiarlos. Antes, a diferencia de los botones y del cortacésped, salía un error interno con traza.
- **El alta ya no falla con «error desconocido»** si el robot contesta algo raro al pedirle el modelo: ahora dice que no pudo conectar y se puede reintentar.

#### Avisos en el móvil
- **Las dos Raspberry se ponen al día con las suscripciones al arrancar.** Si una estaba apagada cuando alguien activó los avisos, tras una conmutación la otra no tenía a nadie a quien avisar. Ahora, al arrancar (y si falla la copia) la que tenga la lista más nueva gana, sin tocar la versión.
- Pruebas nuevas: corte de Bluetooth en un interruptor, alta con modelo ilegible y respuesta firmada de la copia entre Pis.


## v0.3.20 · Home Assistant arranca sin esperar al robot

_Con el robot fuera de alcance, cada arranque de Home Assistant esperaba ~100 s a que conectara; ahora la primera lectura va en segundo plano._

#### Integración
- **El arranque de HA ya no espera al robot.** Si ya se conoce (sondeo guardado), las entidades se crean al momento con los últimos datos y la primera lectura va en segundo plano. Antes, con el robot lejos, HA avisaba «Waiting for integrations to complete setup» mientras hacía 5 intentos de 20 s.
- Las órdenes siguen sin poder usarse hasta que conecte, y un PIN que deja de valer sigue abriendo la reautenticación.
- Prueba nueva: el arranque termina aunque la lectura no acabe nunca.


## v0.3.19 · Los avisos de avería, vuelco, levantado y parado ya llegan al móvil

_Los avisos con plazo fijo no saltaban nunca: el temporizador exigía que no quedara espera, y en esos avisos la espera es siempre la misma._

#### Avisos en el móvil
- **Arreglado: avería, vuelco, levantado y parado no avisaban nunca.** Al acabar el plazo (2 min, 30 s, 2 min, 10 min) se comprobaba «no falta nada», que solo se cumple en los avisos de «sin conexión». Ahora basta con que el problema siga.
- Prueba nueva que cubre la decisión de avisar.


## v0.3.18 · iPhone: sin degradado arriba y barra de pestañas abajo del todo

_En el iPhone la parte de arriba ya no tapa «Mis robots» ni «en directo», la barra de pestañas baja hasta la raya de inicio y las órdenes rápidas caben en una fila._

#### App (panel web)
- **Sin degradado arriba en el iPhone**: franja opaca del color de la app detrás de la hora; la cabecera empieza debajo y no se corta al bajar.
- **El aviso «Suelta para actualizar» ya no asoma** debajo de la hora (con la muesca se escondía solo a medias).
- **Barra de pestañas más abajo**: deja solo el hueco de la raya de inicio, no la zona segura entera.
- **Órdenes rápidas en una fila**: la etiqueta va encima y los botones usan todo el ancho (sin «8 h» o «Siempre» sueltos debajo).


## v0.3.17 · Tarjeta sin textos partidos y avisos bloqueados explicados

_En la tarjeta de Home Assistant el estado del robot ya no se parte por el lápiz de renombrar, y la app explica cómo desbloquear los avisos en vez de enseñar un botón que no funciona._

#### Tarjeta de Home Assistant
- **El lápiz de renombrar pasa a la esquina** del robot elegido: «En la base · 100%» cabe en una línea.
#### App (panel web)
- **Avisos bloqueados en el móvil**: ya no sale «Activar avisos» (no podría hacer nada); dice dónde desbloquearlos.
- Simulador de pruebas: el Landroid devuelve su propio historial (estados de cortacésped), no el del McCulloch.


## v0.3.16 · Barra superior del color de la app y todo ajustado a la pantalla

_La barra de estado del móvil ya no sale oscura sobre la app clara, y el inicio cabe entero en móviles pequeños y en horizontal._

#### App (panel web)
- **Barra superior del color de la app**: theme-color claro u oscuro según el modo del móvil y barra de estado normal en iPhone (antes salía una franja oscura degradada encima).
- **Cabecera sin repetir**: con varios robots dice «Mis robots» y la barra de debajo elige cuál.
- **Móviles pequeños (SE)**: jardín más bajo y sin la regla de horas, así Cortar / Pausa / Base se ven sin bajar.
- **En horizontal**: jardín a la izquierda y «Ahora» con los botones a la derecha, todo en una pantalla.
- Órdenes rápidas en rejilla: ningún botón cortado («Siempre» ya no sale «Siemp…»).


## v0.3.15 · Inicio ajustado al móvil: botones normales y nada cortado

_El inicio rediseñado se ajusta a pantallas de móvil: botones de una línea y altura normal, nombres enteros, y todo a la vista sin bajar._

#### App (panel web)
- **Botones Cortar / Pausa / Base de altura normal** (54 px): icono al lado del texto y una sola línea; antes medían 100 px en móviles de 360 px y «A la base» se partía.
- **Nombres de robot enteros** en la barra (el punto de estado pasa a la línea de debajo); si no caben, dos líneas, nunca «…».
- **El jardín se adapta al alto del móvil**: en pantallas bajas los botones se ven sin bajar.
- «Ahora» en una frase (sin «zona 1 · 100 % del día» pegado) y «Hoy 0 h» en vez de «0,0 h».


## v0.3.14 · Inicio rediseñado: qué hace, por qué y qué toca

_La pantalla de inicio se ordena de arriba abajo: quién es y cómo está, el jardín con la batería, una frase que explica el estado con la barra del día, y el botón que toca._

#### App (panel web)
- **Cabecera con el robot que ves** y su estado en una frase («Parado · 51 %»); fuera el «Mis robots» y el «2 ▾» que repetían la barra.
- **Batería arriba a la derecha** del jardín, con su nivel y el rayo si carga.
- **«Ahora»**: un solo estado y con motivo (p. ej. «Parado en su franja. Debería cortar hasta las 22:10. ¿Lo has pausado tú?»), y la **barra del día** con las franjas de hoy y una raya en la hora de ahora.
- **El botón grande hace lo que toca**: «Seguir cortando» si está parado en su franja, «Pausa» si corta, «Cortar» en la base.
- Cifras en una línea (hoy, semana, cuchillas); órdenes rápidas en dos filas (cortar y aparcar).
- Barra de robots en una línea por robot; mantener pulsado le cambia el nombre. La barra y la cabecera dicen lo mismo que el «Ahora» («Parado», no «Sin actividad»).
- El jardín queda limpio (lo dice el «Ahora») y la conexión técnica pasa a la ficha del robot en Ajustes.


## v0.3.13 · Horario del Landroid desde la app, franja a franja

_El horario del Landroid ya se cambia desde la app: una franja cada vez, y la app enseña que se está aplicando hasta que la nube de Worx lo confirma._

#### App (panel web) · Landroid
- **Franjas del horario**: añadir, cambiar (día, horas y si repasa los bordes) o quitar, de una en una.
- **La limitación, a la vista**: la nube de Worx tarda unos minutos en aplicar cada cambio y dos seguidos se pisan (probado en el robot real). Tras mandar uno sale «⏳ Aplicando…» y no se puede hacer otro hasta verlo hecho; si en 10 minutos no se confirma, avisa para mirarlo en la app de Worx. El pendiente sigue aunque se cierre la app.
- Como mucho dos franjas por día (lo que guarda el robot); la app no deja pasar de ahí ni repetir una hora.

#### App (panel web)
- Los avisos que se ocultan ya se ocultan de verdad (el estilo les ganaba).


## v0.3.12 · Landroid: cortar a ratos, más ajustes y mantenimiento

_El Landroid gana órdenes y ajustes en la app: cortar 30 min, 1 h o 2 h, sus ajustes con número y zona, y poner a cero los contadores al cambiar cuchillas o batería._

#### App (panel web) · Landroid
- **Cortar ahora durante 30 min, 1 h o 2 h** (el corte puntual de Worx, de 10 min a 2 h).
- **Más ajustes**: espera tras la lluvia, extensión del horario, fuerza de las ruedas y zona, además de atajos de Off Limits y actualizar solo. Se guardan al cambiarlos y se apagan sin conexión.
- **Mantenimiento**: «Cuchillas nuevas» y «Batería nueva» ponen a cero sus contadores, con confirmación.
- El horario se ve agrupado por franjas (los días con la misma hora juntos).
- El horario sigue cambiándose desde la app de Worx: probado en el robot real, la nube tarda minutos en aplicar cada franja y varias seguidas se pisan, así que grabarlo desde aquí podría dejarlo a medias.

#### App (panel web)
- Las órdenes y los ajustes van al robot que se está viendo (antes «cortar durante» iba siempre al primero).
- Tras una orden, lo que no tiene conexión se vuelve a apagar al momento.


## v0.3.11 · Horario en una fila y ajustes claros sin conexión

_La app ordena mejor el editor de horario y deja claro qué ajustes no se saben mientras el robot no está conectado._

#### App (panel web)
- **Los 7 días de cada franja en una fila**: el domingo ya no baja solo a otra línea en móviles estrechos.
- **Ajustes sin conexión atenuados**: los interruptores del robot (modo fiesta, bloqueo, modo ECO…) salían como «apagados» sin saberse; ahora se ven atenuados con «se sabrá al conectar».
- La barra de robots enseña estado y batería en una sola línea.
- La lista de móviles con avisos se copia entre los dos servidores con versión: una copia vieja reenviada no vuelve a dar de alta un móvil, y se guarda entera o nada.


## v0.3.10 · El horario no se puede borrar sin querer y el PIN no cuenta fallos de más

_Con el robot sin conectar, la app ya no ofrece un horario vacío que al guardar borraría el de verdad; el PIN no gasta intentos de más y la tarjeta avisa si una orden falla._

#### App (panel web)
- **El horario no se puede borrar sin querer**: con el robot sin leer (fuera de alcance desde que arrancó HA), la app decía «sin horario» y dejaba guardar uno nuevo encima del de verdad. Ahora dice «se sabrá al conectar» y no deja editarlo hasta que el robot conecte.
- **Elegir una hora ya no se corta**: la actualización de cada 5 s no rehace el editor mientras el selector de hora está abierto.
- **PIN**: un solo envío a la vez (el último dígito + Enter contaba dos fallos), la longitud se vuelve a pedir si falló al arrancar, y un corte de red dice «sin conexión» en vez de quedarse colgado. Igual en la contraseña de cada robot.
- Franjas que pasan de medianoche ya no salen como «26:00»; tirar para actualizar dice «Sin conexión» si no llegó nada y no se queda enganchado; la barra de robots no se rehace si no cambia (se comía algún toque); los días del cambio de hora cuentan bien.

#### Tarjeta
- **Las órdenes que fallan avisan** (antes se perdían en silencio).
- Cambiar de robot en el editor de la tarjeta cambia también su foto y su color sin recargar.
- Con una entidad mal escrita dice «No encuentro la entidad», no que el robot está fuera de alcance.

#### Integración
- Si una grabación del horario falla a medias, se vuelve a leer el del robot en vez de mostrar el viejo.


## v0.3.9 · Órdenes con mensajes claros, horario bien leído y contraseñas que no se pierden

_Revisión de fallos: las órdenes del robot avisan si las rechaza, el horario recién grabado no sale vacío, y el panel no pierde contraseñas ni avisos con un apagón o un corte de red._

#### Integración
- **Cortar, Pausa y A la base avisan si el robot dice que no**: antes, una orden rechazada parecía hecha. Los cortes de Bluetooth salen como un mensaje claro, no como un error interno.
- **El horario recién grabado no sale vacío** si falla una lectura: da error y se queda el horario que se conocía.

#### App (panel web)
- **Las contraseñas de los robots no se pierden con un apagón**: los archivos se escriben enteros o nada. Si aun así el de nombres y contraseñas estuviera roto, los robots quedan cerrados (antes, abiertos) hasta recibir la copia de la otra Pi.
- **Los avisos que no llegan se reintentan**: un corte de red ya no cuenta como aviso enviado. «Probar aviso» dice la verdad si no llegó.
- La clave de sesión se regenera si estuviera vacía o cortada.
- Avisos de levantado y volcado con qué hacer, el del reloj solo con conexión, y la espera por lluvia del Landroid en su unidad.


## v0.3.8 · Barra de robots más clara y nombres editables desde la tarjeta

_Con dos robots, la barra de arriba muestra la foto y el color de cada uno, y el nombre se cambia desde la propia tarjeta._

#### Tarjeta
- **Barra de robots que se distingue**: cada robot con su foto y su color (amarillo McCulloch, naranja Landroid). El elegido va relleno; el otro, solo con el borde.
- **Cambiar el nombre desde la tarjeta**: el lápiz del robot elegido abre un campo; Enter guarda y Esc cancela. Se guarda en el registro de entidades de Home Assistant, así que se ve igual en todos los móviles. Vacío vuelve al nombre de siempre. Hace falta un usuario administrador.


## v0.3.7 · El robot pisa el césped en la tarjeta

_En la tarjeta el robot ya no flota sobre el horizonte: se coloca en el centro del césped._

#### Tarjeta
- **El robot pisa el césped**: el render trae un margen transparente debajo y el robot quedaba pegado al horizonte, como flotando. Ahora se coloca en el centro del césped (también volcado o levantado).


## v0.3.6 · La tarjeta vuelve a cargar siempre y robots en gris sin conexión

_Arreglo del «error de configuración» de la tarjeta en algunos paneles, robot en gris sobre césped verde cuando no hay conexión e icono de la app más grande._

#### Tarjeta
- **Ya no sale «error de configuración»** (Custom element doesn't exist): algunas tarjetas de HACS cambian el registro de elementos del navegador por otro después de cargar esta, y el nuevo no la conocía. Ahora se vuelve a registrar sola si desaparece.
- **Sin conexión, el césped se queda verde** y solo el robot pasa a gris (opaco, sin transparencia).

#### App (panel web)
- Mismo cambio de aspecto sin conexión: césped verde y robot gris.
- **Icono de la cabecera recortado al robot**: antes salía diminuto dentro del cuadro.
- **Botones apagados sin conexión**: Cortar, Pausa y A la base se ven en gris y, al pulsarlos, explican por qué en vez de esperar a que falle la orden.


## v0.3.5 · Revisión a fondo: jardín nuevo, averías legibles y fallos

_Revisión completa de la app, la tarjeta y la integración: diseño del jardín, averías legibles y una docena de fallos menos._

#### Diseño
- **Jardín nuevo** en la app y en la tarjeta: cielo con degradado (de noche, con estrellas), setos al fondo, césped con franjas de corte, foco de luz bajo el robot y briznas en dos capas.
- **Las averías no tapan la batería**: arriba solo «Avería»; qué avería es y qué hacer, debajo.
- Fundido al cambiar de pestaña y salto suave de la etiqueta cuando cambia el estado.
- Sin conexión y sin horario conocido dice «se sabrá al conectar», no «sin horario».

#### App (panel web)
- **Nombres y contraseñas entre dos servidores**: gana el cambio más nuevo, se reintenta si el otro no responde y se sincronizan al arrancar. Una copia vieja reenviada no pisa nada.
- **Avisos**: un móvil sin red ya no hace repetir avisos; al desbloquear o bloquear un robot, los avisos del móvil se ponen al día solos; solo se aceptan servicios push reales; dos avisos a la vez no se pisan el registro.
- Al desbloquear o cambiar de robot no se ve nada del anterior mientras llegan sus datos.
- Sin dato ya no salen «0 choques» ni «0 ciclos», ni el estado «unknown» en inglés.
- Una sola lectura de datos a la vez: una respuesta lenta y vieja no pisa una nueva.
- La página lleva su versión: una copia guardada sin red se actualiza en cuanto vuelve la red.

#### Integración
- Con un PIN incorrecto la conexión Bluetooth ya no se queda abierta (impedía volver a configurarlo).
- Al descargar la integración se cierra también el «mantener vivo».
- Un sondeo cortado a medias no borra entidades.
- Una lectura fallida del horario no se guarda como «sin horario».
- Los servicios dan mensajes claros en español con el robot fuera de alcance.
- Traducción al inglés completa.

#### Tarjeta
- Las imágenes llevan la versión: nunca se mezclan vistas viejas y nuevas.
- La animación se para con el robot quieto (menos batería en el móvil).
- El horario guardado no se borra por una lectura fallida.

## v0.3.4 · Giro 3D con el dedo, un color por robot y textos sin cortes

_El robot se gira con el dedo, cada robot tiene su color y ya no se ven textos cortados._

#### Novedades
- **El robot se gira con el dedo**, en la app y en la tarjeta: vuelta entera con inercia; a los 3 s vuelve solo a lo que estaba haciendo.
- **Un color y un icono por robot**: amarillo el McCulloch, naranja el Landroid.
- **Teclado numérico** para la contraseña del robot bloqueado.
- **Tirar hacia abajo para actualizar**, y fundido al cambiar de robot.

#### Correcciones
- Nunca se mezcla un robot con otro: mientras cargan sus vistas no se enseña nada, y la app arranca con el último robot visto.
- Textos que no se cortan: barra de robots y averías en dos líneas; la tabla de datos parte los valores largos.
- La pantalla de contraseña tenía el título partido y había un óvalo translúcido sobre el robot.
- La app no se recarga sola mientras escribes una contraseña.

#### Repositorio
- Título, textos, capturas completas y nombres (HACS, complemento y selector de tarjetas) con los dos robots.

## v0.3.3 · Landroid en 3D, tarjeta para dos robots y contraseña por robot

_El Landroid tiene su propio modelo 3D, la tarjeta enseña dos robots, cada robot puede llevar contraseña y todas las averías salen en español._

#### Novedades
- **Modelo 3D del Worx Landroid** hecho en Blender: capó naranja en U con faldón de aletas, chasis negro, batería PowerShare, ruedas de tacos, mando de altura y pantalla con STOP. 24 vistas y base de carga.
- **Tarjeta para dos robots** (`entity_2` y `name_2`, también desde el editor), cada uno con su modelo y sus órdenes.
- **Nombre de cada robot** desde la barra de arriba de la app, igual en todos los móviles.
- **Contraseña por robot**: sin ella, en los demás móviles no se ven sus datos ni se le dan órdenes. Lo comprueba el servidor.
- **Avisos push del Landroid**, con el nombre de cada robot.

#### Correcciones
- **Averías en español**: los 160 códigos traducidos en HA, la app, la tarjeta y los avisos. El sensor de error añade el atributo `descripcion`.
- Al volver a la base el robot se queda a medio entrar; ya no parece aparcado sin cargar.
- El aviso de «sin conexión» ya no se repite cada 6 horas por la misma desconexión.

## v0.3.2 · Dos robots en la app: McCulloch y Worx Landroid

_La app maneja varios robots a la vez; el primero que se suma es un Worx Landroid._

#### Novedades
- **Varios robots en la misma app**: barra arriba con el estado y la batería de cada uno para cambiar de robot, y ficha **Mis robots**. Recuerda el último que viste.
- **Worx Landroid** (integración Landroid Cloud): estado, batería, horario (solo consulta), actividad de 24 h y 7 días, error, lluvia, señal Wi-Fi, uso acumulado, sus interruptores y las órdenes Cortar, Pausa, A la base y Cortar solo los bordes.
- Opción `ROBOTS` (`prefijo:nombre:tipo`), también en el complemento como `robots`.

#### Correcciones
- Sin dato de batería se veía «0 %»; ahora sale «–».
- Los interruptores se desactivan mientras el robot no está conectado.

## v0.3.1 · Vuelta al diseño anterior del robot

_El modelo 3D recupera el diseño de la v0.2.8, más limpio._

#### Diseño
- El modelo 3D vuelve al de la v0.2.8, sin el bloque de teclado sobre la tapa.

#### Repositorio
- `CHANGELOG.md` con toda la historia y notas de versión reescritas.

## v0.3.0 · Avisos push, últimos datos sin cobertura y autoactualización

_La app instalada avisa de averías y desconexiones, y sin cobertura sigue enseñando los últimos datos._

#### Novedades
- **Avisos push en la app instalada**: avería, vuelco, robot levantado, parado en el jardín y 1 o 3 días sin conexión.
  - Sin consultas periódicas: escucha los cambios de Home Assistant.
  - Cada aviso, como mucho una vez cada 6 h y nunca más de 6 al día.
- **Últimos datos sin cobertura**: con el robot lejos se siguen viendo horario, batería y estadísticas. Se guardan en disco y sobreviven a los reinicios.
- Sensor **Última conexión**, siempre disponible.
- La app se recarga sola cuando hay una versión nueva.
- Plantilla de avisos para la app de Home Assistant (`blueprints/`).

## v0.2.8 · Modelo más realista y base de carga con piloto

_Más detalle en el robot y una base con piloto que parpadea al cargar._

#### Novedades
- Modelo más realista: radios curvos, neumático en espiga y línea de faldón.
- Base de carga con piloto que parpadea mientras carga, en la app y en la tarjeta.
- En la tarjeta, el robot entra rodando en la base y sale marcha atrás.

#### Correcciones
- Sin conexión, el próximo corte se calcula con el horario guardado.

## v0.2.7 · Tarjeta bien encuadrada en pantallas anchas

_El robot ya no se sale de la tarjeta en pantallas anchas._

#### Correcciones
- El robot se dimensiona por la altura de la escena: no se sale del recuadro y apoya en el césped.
- El robot volcado se ve por encima de la hierba.

## v0.2.6 · Modelo 3D propio hecho en Blender

_El robot y su base pasan a ser un modelo 3D propio, sin logotipos, renderizado desde 24 ángulos._

#### Novedades
- Robot y base de carga generados por script en Blender (`tools/blender`), sin logotipos.
- Al cortar, el robot gira de verdad al final de cada pasada.
- Al volver entra rodando en la base y al salir se separa marcha atrás.
- Quieto, se puede girar arrastrando el dedo.
- Indicaciones en cada estado: hasta qué hora corta, cuánto le falta para cargar, qué hacer si se vuelca.

## v0.2.5 · Robot que gira en 3D y horas cortadas por día

_El robot gira en 3D al cortar y al volcarse, y hay una gráfica de la semana._

#### Novedades
- El robot gira en 3D al final de cada pasada y da la vuelta si se vuelca.
- Gráfica de horas cortadas por día de la última semana.

#### Seguridad
- Cabeceras de seguridad en la app: política de contenido y nada de marcos ajenos.

#### App (panel web)
- Punto de salud `/api/salud` para comprobar los despliegues.

#### Repositorio
- README con capturas.

## v0.2.4 · Revisión de seguridad y fiabilidad

_Más seguridad en la app y una integración que aguanta mejor los cortes de Bluetooth._

#### Seguridad
- Lista blanca de órdenes estricta: una sola entidad del robot, nunca listas separadas por comas.
- Límite global de intentos de PIN, además del límite por dirección.
- Las sesiones dependen del PIN: si lo cambias, las anteriores dejan de valer.
- El diagnóstico descargable va sin MAC, números de serie ni nombre del robot.

#### Integración
- Si el robot está lejos al arrancar, ya no desaparece de HA: sale como no disponible y reintenta solo.
- Todas las órdenes Bluetooth esperan a que termine de grabarse el horario.
- Paso para cambiar el PIN del robot desde la interfaz.
- «Parado en el jardín» se muestra como pausa, no como avería.

#### Tarjeta
- Los textos de los sensores se pintan siempre como texto.
- Las fechas salen en la zona horaria de Home Assistant.

## v0.2.3 · Foto propia en la tarjeta y app sin zoom

_Puedes poner tu propia foto del robot en la tarjeta, y la app deja de ampliarse por error._

#### Tarjeta
- Opción `image` para usar tu propia foto; no se pierde al actualizar.

#### App (panel web)
- Sin zoom por doble toque, por pellizco ni al escribir, como una app nativa.

## v0.2.2 · La tarjeta carga siempre y los datos llegan desde el arranque

_La tarjeta ya no falla en la app del móvil y los datos lentos aparecen desde la primera lectura._

#### Correcciones
- La tarjeta se registra también como recurso de Lovelace: la app de Home Assistant la carga aunque tenga la página guardada.
- Estadísticas, ajustes y horario se leen en la primera lectura tras arrancar; antes tardaban 10 minutos si el equipo acababa de encenderse.
- La tarjeta reconoce las entidades creadas con versiones anteriores.

## v0.2.1 · Primera versión pública

_Integración Bluetooth sin nube para robots McCulloch ROB, Husqvarna Automower, Gardena SILENO y Flymo Easilife, con tarjeta animada y panel web._

#### Integración
- Unas 50 entidades: batería, estado, actividad, próximo corte, avería, choques, levantado, volcado, estadísticas y ajustes.
- Órdenes: cortar, pausa y volver a la base.
- Servicios: editar el horario semanal (`set_schedule`), cortar o aparcar X horas (`mow_for`, `park_for`), enviar cualquier comando del protocolo (`send_command`) y comprobar qué responde cada modelo (`probe`).
- Librería AutoMower-BLE incluida con dos arreglos: espera de 1 s antes de abrir el canal y respuestas de un solo campo.

#### Tarjeta
- Va dentro de la integración: robot animado según su estado, batería, próximo corte y órdenes rápidas.

#### App (panel web)
- Instalable en el móvil como una app: como complemento de Home Assistant, en Docker o en una Raspberry.

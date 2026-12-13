# Catálogo de iconos de LANCTL


## Almacenamiento

```text
data/lc/icons/
├── router.jpg
├── switch.jpg
└── icons.json
```

Los recursos deben ser JPEG completos de exactamente `125×125` píxeles. El
catálogo se regenera al iniciar LANCTL y contiene identificador, nombre,
archivo, dimensiones, SHA-256, categoría, etiquetas, propietario y fecha.
Archivos inválidos se anotan en `errors` sin impedir el inicio del programa.

## Extensión LCP

Un plugin puede aportar iconos mediante `api/api.map`:

```json
{
  "extensions": [
    {
      "id": "example.icon.router",
      "type": "icon",
      "specification": {
        "file": "assets/ui/router.jpg",
        "iconId": "device.router.example",
        "name": "Router Example",
        "category": "device",
        "tags": ["router", "network"]
      }
    }
  ]
}
```

Requiere `icon.register`. La ruta debe permanecer dentro del plugin. Al
desactivarlo, sus iconos desaparecen del catálogo sin borrar el paquete.

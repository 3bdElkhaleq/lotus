package com.dn0ne.player.ui.theme

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.blur
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.unit.dp

/**
 * Vexa glass palette, taken from the six colours the user picked for Vexa:
 * indigo #1C1E3A, plum #40263A, wine #6D324F, rust #B85C4A, amber #E89F6E,
 * cream #F7E6C4.
 */
object VexaPalette {
    val Indigo = Color(0xFF1C1E3A)
    val DeepIndigo = Color(0xFF14152B)
    val Plum = Color(0xFF40263A)
    val Wine = Color(0xFF6D324F)
    val Rust = Color(0xFFB85C4A)
    val Amber = Color(0xFFE89F6E)
    val Cream = Color(0xFFF7E6C4)
    val CreamBright = Color(0xFFFDF7EA)
    val Sand = Color(0xFFEDCBAB)
}

private fun panel(alpha: Float): Color = Color.White.copy(alpha = alpha.coerceIn(0f, 1f))

/** Dark Vexa scheme: cream text on indigo/plum, amber accents, glass panels. */
fun vexaDarkScheme(panelAlpha: Float): ColorScheme {
    val glass = panel(panelAlpha)
    val glassStrong = panel((panelAlpha * 1.8f).coerceAtMost(0.9f))
    return darkColorScheme(
        primary = VexaPalette.Amber,
        onPrimary = VexaPalette.DeepIndigo,
        primaryContainer = VexaPalette.Wine,
        onPrimaryContainer = VexaPalette.Cream,
        inversePrimary = VexaPalette.Rust,
        secondary = VexaPalette.Rust,
        onSecondary = VexaPalette.CreamBright,
        secondaryContainer = VexaPalette.Plum,
        onSecondaryContainer = VexaPalette.Cream,
        tertiary = VexaPalette.Amber,
        onTertiary = VexaPalette.DeepIndigo,
        tertiaryContainer = VexaPalette.Wine,
        onTertiaryContainer = VexaPalette.Cream,
        background = VexaPalette.Indigo,
        onBackground = VexaPalette.Cream,
        surface = VexaPalette.Indigo,
        onSurface = VexaPalette.Cream,
        surfaceVariant = VexaPalette.Plum,
        onSurfaceVariant = VexaPalette.Cream.copy(alpha = 0.72f),
        inverseSurface = VexaPalette.Cream,
        inverseOnSurface = VexaPalette.Indigo,
        error = Color(0xFFE57373),
        onError = VexaPalette.DeepIndigo,
        errorContainer = VexaPalette.Wine,
        onErrorContainer = VexaPalette.Cream,
        outline = VexaPalette.Cream.copy(alpha = 0.24f),
        outlineVariant = VexaPalette.Cream.copy(alpha = 0.12f),
        scrim = Color(0xCC0A0A12),
        surfaceBright = VexaPalette.Plum,
        surfaceDim = VexaPalette.DeepIndigo,
        surfaceContainer = glass,
        surfaceContainerHigh = glassStrong,
        surfaceContainerHighest = glassStrong,
        surfaceContainerLow = glass,
        surfaceContainerLowest = glass,
    )
}

/** Light Vexa scheme: indigo text on cream, rust accents, milky glass panels. */
fun vexaLightScheme(panelAlpha: Float): ColorScheme {
    val glass = panel((panelAlpha + 0.42f).coerceAtMost(0.95f))
    val glassStrong = panel((panelAlpha + 0.55f).coerceAtMost(0.97f))
    return lightColorScheme(
        primary = VexaPalette.Rust,
        onPrimary = VexaPalette.CreamBright,
        primaryContainer = VexaPalette.Amber,
        onPrimaryContainer = VexaPalette.Indigo,
        inversePrimary = VexaPalette.Amber,
        secondary = VexaPalette.Wine,
        onSecondary = VexaPalette.CreamBright,
        secondaryContainer = VexaPalette.Amber.copy(alpha = 0.55f),
        onSecondaryContainer = VexaPalette.Indigo,
        tertiary = VexaPalette.Wine,
        onTertiary = VexaPalette.CreamBright,
        tertiaryContainer = VexaPalette.Amber.copy(alpha = 0.45f),
        onTertiaryContainer = VexaPalette.Indigo,
        background = VexaPalette.Cream,
        onBackground = VexaPalette.Indigo,
        surface = VexaPalette.Cream,
        onSurface = VexaPalette.Indigo,
        surfaceVariant = VexaPalette.CreamBright,
        onSurfaceVariant = VexaPalette.Indigo.copy(alpha = 0.68f),
        inverseSurface = VexaPalette.Indigo,
        inverseOnSurface = VexaPalette.Cream,
        error = Color(0xFF9C2B2B),
        onError = VexaPalette.CreamBright,
        errorContainer = Color(0xFFF4C7C3),
        onErrorContainer = Color(0xFF410002),
        outline = VexaPalette.Indigo.copy(alpha = 0.20f),
        outlineVariant = VexaPalette.Indigo.copy(alpha = 0.10f),
        scrim = Color(0x66000000),
        surfaceBright = VexaPalette.CreamBright,
        surfaceDim = VexaPalette.Sand,
        surfaceContainer = glass,
        surfaceContainerHigh = glassStrong,
        surfaceContainerHighest = glassStrong,
        surfaceContainerLow = glass,
        surfaceContainerLowest = glass,
    )
}

@Composable
fun VexaTheme(
    isDark: Boolean,
    panelAlpha: Float = 0.075f,
    content: @Composable () -> Unit,
) {
    MaterialTheme(
        colorScheme = if (isDark) vexaDarkScheme(panelAlpha) else vexaLightScheme(panelAlpha),
        typography = Typography,
        content = content,
    )
}

/** The base Vexa gradient, used wherever a full-screen backdrop is needed. */
fun vexaBackdropBrush(isDark: Boolean): Brush = if (isDark) {
    Brush.verticalGradient(
        listOf(VexaPalette.Indigo, Color(0xFF2A1E3C), VexaPalette.Plum)
    )
} else {
    Brush.verticalGradient(
        listOf(VexaPalette.CreamBright, VexaPalette.Cream, VexaPalette.Sand)
    )
}

/**
 * The warm gradient the whole app sits on: indigo to plum in the dark theme,
 * cream to sand in the light one, with two soft glows whose edge sharpness
 * follows the blur strength from the glass settings.
 */
@Composable
fun VexaBackdrop(
    blurRadius: Int = 28,
    modifier: Modifier = Modifier,
) {
    val isDark = MaterialTheme.colorScheme.background.luminance() < 0.5f
    Box(modifier = modifier.background(vexaBackdropBrush(isDark))) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .blur(blurRadius.coerceAtLeast(0).dp)
                .background(
                    Brush.radialGradient(
                        colors = listOf(
                            if (isDark) VexaPalette.Amber.copy(alpha = 0.38f)
                            else VexaPalette.Amber.copy(alpha = 0.55f),
                            Color.Transparent,
                        ),
                        radius = 900f,
                    )
                )
        )
        Box(
            modifier = Modifier
                .fillMaxSize()
                .blur(blurRadius.coerceAtLeast(0).dp)
                .background(
                    Brush.radialGradient(
                        colors = listOf(
                            if (isDark) VexaPalette.Rust.copy(alpha = 0.34f)
                            else VexaPalette.Rust.copy(alpha = 0.30f),
                            Color.Transparent,
                        ),
                        radius = 1100f,
                    )
                )
        )
    }
}

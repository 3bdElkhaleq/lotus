package com.dn0ne.player.setup.presentation

import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.foundation.background
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.dn0ne.player.setup.presentation.components.AudioPermissionPage
import com.dn0ne.player.setup.presentation.components.MusicScanPage
import com.dn0ne.player.setup.presentation.components.WelcomePage
import com.dn0ne.player.ui.theme.VexaBackdrop
import com.dn0ne.player.ui.theme.VexaTheme

@Composable
fun SetupScreen(
    viewModel: SetupViewModel,
    requestAudioPermission: () -> Unit,
    onFolderPick: (scan: Boolean) -> Unit,
    onFinishSetupClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val startDestination = viewModel.startDestination

    val navController = rememberNavController()

    VexaTheme(isDark = isSystemInDarkTheme()) {
    Box(modifier = Modifier.fillMaxSize()) {
    VexaBackdrop(blurRadius = 26)

    NavHost(
        navController = navController,
        startDestination = startDestination,
        enterTransition = {
            slideInHorizontally(initialOffsetX = { it })
        },
        exitTransition = {
            slideOutHorizontally(targetOffsetX = { -it })
        },
        popEnterTransition = {
            slideInHorizontally(initialOffsetX = { -it })
        },
        popExitTransition = {
            slideOutHorizontally(targetOffsetX = { it })

        }
    ) {
        composable<SetupPage.Welcome> {
            WelcomePage(
                onGetStartedClick = {
                    navController.navigate(SetupPage.AudioPermission)
                },
                modifier = modifier
                    .fillMaxSize()
                    .background(color = Color.Transparent)
                    .safeDrawingPadding()
            )
        }

        composable<SetupPage.AudioPermission> {
            val isAudioPermissionGranted = viewModel.isAudioPermissionGranted.collectAsState()
            AudioPermissionPage(
                onGrantAudioPermissionClick = requestAudioPermission,
                onNextClick = {
                    if (viewModel.isSetupComplete) {
                        viewModel.onFinishSetupClick()
                        onFinishSetupClick()
                    } else {
                        navController.navigate(SetupPage.MusicScan)
                    }
                },
                isAudioPermissionGrantedState = isAudioPermissionGranted,
                modifier = modifier
                    .fillMaxSize()
                    .background(color = Color.Transparent)
                    .safeDrawingPadding()
            )
        }

        composable<SetupPage.MusicScan> {
            val foldersWithAudio by viewModel.foldersWithAudio.collectAsState()
            MusicScanPage(
                settings = viewModel.settings,
                musicScanner = viewModel.musicScanner,
                onFolderPick = onFolderPick,
                foldersWithAudio = foldersWithAudio,
                onScanFoldersClick = viewModel::onScanFoldersClick,
                onNextClick = {
                    viewModel.onFinishSetupClick()
                    onFinishSetupClick()
                },
                modifier = modifier
                    .fillMaxSize()
                    .background(color = Color.Transparent)
                    .safeDrawingPadding()
            )
        }
    }
    }
    }
}
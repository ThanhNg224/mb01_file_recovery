package com.meta.brain.file.recovery

import android.app.Application
import androidx.lifecycle.DefaultLifecycleObserver
import androidx.lifecycle.LifecycleOwner
import androidx.lifecycle.ProcessLifecycleOwner
import dagger.hilt.android.HiltAndroidApp

@HiltAndroidApp
class App : Application(), DefaultLifecycleObserver {

    override fun onCreate() {
        super<Application>.onCreate()

        // Register lifecycle observer to handle app-level lifecycle events
        ProcessLifecycleOwner.get().lifecycle.addObserver(this)
    }

    override fun onStart(owner: LifecycleOwner) {
        super.onStart(owner)
        // App moved to foreground
        // Previous MetaBrain DataManager.setStartActivity call removed
    }

    override fun onStop(owner: LifecycleOwner) {
        super.onStop(owner)
        // App moved to background
    }
}
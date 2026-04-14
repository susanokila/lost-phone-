# /*
#  * Minimal Android example to remotely get phone info via SMS commands.
#  * The app listens for incoming SMS with a secret keyword and replies with info.
#  *
#  * Note:
#  * - Requires permissions in AndroidManifest.xml:
#  *   &lt;uses-permission android:name="android.permission.RECEIVE_SMS" /&gt;
#  *   &lt;uses-permission android:name="android.permission.SEND_SMS" /&gt;
#  *   &lt;uses-permission android:name="android.permission.READ_PHONE_STATE" /&gt;
#  * - You must install this on your phone and grant permissions.
#  * - Works only if phone is on and has network.
#  * - Secret keyword is "INFOREQ"
#  * - Reply includes the phone number, IMEI, and battery status.
#  */

package com.example.remotephoneinfo;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.BatteryManager;
import android.provider.Telephony;
import android.telephony.SmsMessage;
import android.telephony.SmsManager;
import android.telephony.TelephonyManager;
import android.util.Log;

public class SmsReceiver extends BroadcastReceiver {

    private static final String TAG = "SmsReceiver";
    private static final String SECRET_COMMAND = "INFOREQ";

    @Override
    public void onReceive(Context context, Intent intent) {
        if (Telephony.Sms.Intents.SMS_RECEIVED_ACTION.equals(intent.getAction())) {
            for (SmsMessage smsMessage : Telephony.Sms.Intents.getMessagesFromIntent(intent)) {
                String messageBody = smsMessage.getMessageBody();
                String sender = smsMessage.getOriginatingAddress();
                Log.d(TAG, "Received SMS from " + sender + ": " + messageBody);

                if (messageBody.trim().equalsIgnoreCase(SECRET_COMMAND)) {
                    // Retrieve phone info
                    String reply = getPhoneInfo(context);
                    sendSms(sender, reply);
                    Log.d(TAG, "Sent info SMS to " + sender);
                }
            }
        }
    }

    private String getPhoneInfo(Context context) {
        StringBuilder info = new StringBuilder();

        // Get TelephonyManager for IMEI and phone number
        TelephonyManager telephonyManager = (TelephonyManager) context.getSystemService(Context.TELEPHONY_SERVICE);

        String imei = "Unavailable";
        String lineNumber = "Unavailable";

        try {
            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.Q) {
                imei = "Access to IMEI restricted on Android 10+";
            } else {
                imei = telephonyManager.getDeviceId();
            }
        } catch (SecurityException e) {
            imei = "Permission denied for IMEI";
        }

        try {
            lineNumber = telephonyManager.getLine1Number();
            if (lineNumber == null || lineNumber.isEmpty()) {
                lineNumber = "Unavailable";
            }
        } catch (SecurityException e) {
            lineNumber = "Permission denied for phone number";
        }

        // Get battery level info
        IntentFilter ifilter = new IntentFilter(Intent.ACTION_BATTERY_CHANGED);
        Intent batteryStatus = context.registerReceiver(null, ifilter);
        int level = -1;
        int scale = -1;
        if (batteryStatus != null) {
            level = batteryStatus.getIntExtra(BatteryManager.EXTRA_LEVEL, -1);
            scale = batteryStatus.getIntExtra(BatteryManager.EXTRA_SCALE, -1);
        }
        float batteryPct = (level >=0 && scale > 0) ? (level * 100) / (float)scale : -1;

        info.append("Phone Info:\n");
        info.append("IMEI: ").append(imei).append("\n");
        info.append("Line Number: ").append(lineNumber).append("\n");
        info.append("Battery Level: ").append(batteryPct >= 0 ? batteryPct + "%" : "Unavailable").append("\n");

        return info.toString();
    }

    private void sendSms(String phoneNumber, String message) {
        try {
            SmsManager smsManager = SmsManager.getDefault();
            smsManager.sendTextMessage(phoneNumber, null, message, null, null);
        } catch (Exception e) {
            Log.e(TAG, "Failed to send SMS", e);
        }
    }
}


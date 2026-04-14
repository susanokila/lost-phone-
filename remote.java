package com.example.remotephoneinfo;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.BatteryManager;
import android.os.Build;
import android.provider.Telephony;
import android.telephony.SmsManager;
import android.telephony.SmsMessage;
import android.telephony.TelephonyManager;
import android.util.Log;
public class SmsReceiver extends BroadcastReceiver {

    private static final String TAG = "SmsReceiver";
    private static final String SECRET_COMMAND = "INFOREQ";

    @Override
    public void onReceive(Context context, Intent intent) {
        if (Telephony.Sms.Intents.SMS_RECEIVED_ACTION.equals(intent.getAction())) {
            SmsMessage[] messages = Telephony.Sms.Intents.getMessagesFromIntent(intent);
            for (SmsMessage smsMessage : messages) {
                String messageBody = smsMessage.getMessageBody();
                String sender = smsMessage.getOriginatingAddress();

                Log.d(TAG, "Received SMS from " + sender + ": " + messageBody);

                if (messageBody != null && messageBody.trim().equalsIgnoreCase(SECRET_COMMAND)) {
                    String reply = getPhoneInfo(context);
                    sendSms(context, sender, reply);
                    Log.d(TAG, "Sent info SMS to " + sender);
                }
            }
        }
    }

    private String getPhoneInfo(Context context) {
        StringBuilder info = new StringBuilder();

        TelephonyManager telephonyManager = (TelephonyManager) context.getSystemService(Context.TELEPHONY_SERVICE);

        String imei = "Unavailable";
        String lineNumber = "Unavailable";

        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                imei = "Access to IMEI restricted on Android 10+";
            } else {
                imei = telephonyManager.getDeviceId();
            }
        } catch (SecurityException e) {
            imei = "Permission denied for IMEI";
        } catch (Exception e) {
            imei = "Error getting IMEI";
        }

        try {
            lineNumber = telephonyManager.getLine1Number();
            if (lineNumber == null || lineNumber.isEmpty()) {
                lineNumber = "Unavailable";
            }
        } catch (SecurityException e) {
            lineNumber = "Permission denied for phone number";
        } catch (Exception e) {
            lineNumber = "Error getting phone number";
        }

        IntentFilter ifilter = new IntentFilter(Intent.ACTION_BATTERY_CHANGED);
        Intent batteryStatus = context.registerReceiver(null, ifilter);

        float batteryPct = -1f;
        if (batteryStatus != null) {
            int level = batteryStatus.getIntExtra(BatteryManager.EXTRA_LEVEL, -1);
            int scale = batteryStatus.getIntExtra(BatteryManager.EXTRA_SCALE, -1);
            if (level >= 0 && scale > 0) {
                batteryPct = (level * 100) / (float) scale;
            }
        }

        info.append("Phone Info:\n");
        info.append("IMEI: ").append(imei).append("\n");
        info.append("Line Number: ").append(lineNumber).append("\n");
        info.append("Battery Level: ").append(batteryPct >= 0 ? batteryPct + "%" : "Unavailable").append("\n");

        return info.toString();
    }

    private void sendSms(Context context, String phoneNumber, String message) {
        try {
            SmsManager smsManager = SmsManager.getDefault();
            smsManager.sendTextMessage(phoneNumber, null, message, null, null);
        } catch (SecurityException e) {
            Log.e(TAG, "Permission denied to send SMS", e);
        } catch (Exception e) {
            Log.e(TAG, "Failed to send SMS", e);
        }
    }
}

require('dotenv').config();
const { Client, GatewayIntentBits, ActionRowBuilder, ButtonBuilder, ButtonStyle, PermissionFlagsBits, AttachmentBuilder } = require('discord.js');
const { Pool } = require('pg');
const keep_alive = require('./keep_alive.js')
const client = new Client({
  intents: [
    GatewayIntentBits.Guilds,
    GatewayIntentBits.GuildMessages,
    GatewayIntentBits.MessageContent,
    GatewayIntentBits.GuildMembers
  ]
});

const pool = new Pool({
  connectionString: process.env.DATABASE_URL
});

const PREFIX = '$';

client.once('ready', () => {
  console.log(`✅ Bot is online as ${client.user.tag}`);
});

client.on('messageCreate', async (message) => {
  if (message.author.bot || !message.content.startsWith(PREFIX)) return;

  const args = message.content.slice(PREFIX.length).trim().split(/ +/);
  const command = args.shift().toLowerCase();

  if (command === 'imagine') {
    const row = new ActionRowBuilder()
      .addComponents(
        new ButtonBuilder()
          .setCustomId('interested')
          .setLabel('Interested')
          .setStyle(ButtonStyle.Success),
        new ButtonBuilder()
          .setCustomId('not_interested')
          .setLabel('Not Interested')
          .setStyle(ButtonStyle.Danger)
      );

    await message.reply({
      content: `You just got scammed, Wanna be a Hitter like us?

1. You find victim in the trading servers (Adopt Me, PSX, MM2, Pets go, etc)
2. You get victim to use our middleman service
3. We will help you to scam the item/crypto/usd etc
4. After we get victim's item you and mm will split the hit item

Make sure to check out the guide in for everything you need to know. # 

**STAFF IMPORTANT** 

If you're ready, click the button below to start hitting and join the team!`,
      components: [row]
    });
  }

  if (command === 'mmfee') {
    const row = new ActionRowBuilder()
      .addComponents(
        new ButtonBuilder()
          .setCustomId('fee_100')
          .setLabel('100%')
          .setStyle(ButtonStyle.Primary),
        new ButtonBuilder()
          .setCustomId('fee_50')
          .setLabel('50%')
          .setStyle(ButtonStyle.Primary)
      );

    await message.reply({
      content: `Please be patient while the Middleman calculates the exact service fee.

📝 Before proceeding, agree on how the fee will be covered:

Options:
• Split Payment (50/50)
• Full Payment (100%)

⚠️ Once you confirm, this cannot be reversed.

🔒 Your items are securely held during the trade.`,
      components: [row]
    });
  }

  if (command === 'ask') {
    await message.reply({
      content: `* What is Your Roblox username and * can you join private servers.`
    });
  }

  if (command === 'confirm') {
    const row = new ActionRowBuilder()
      .addComponents(
        new ButtonBuilder()
          .setCustomId('confirm_trade')
          .setLabel('Confirm')
          .setStyle(ButtonStyle.Success),
        new ButtonBuilder()
          .setCustomId('decline_trade')
          .setLabel('Decline')
          .setStyle(ButtonStyle.Danger)
      );

    await message.reply({
      content: '## do we both confirm this trade',
      components: [row]
    });
  }

  if (command === 'mminfo') {
    const attachment = new AttachmentBuilder('attached_assets/images_1762633446346.jpeg');
    
    const row = new ActionRowBuilder()
      .addComponents(
        new ButtonBuilder()
          .setCustomId('understood')
          .setLabel('Understood')
          .setStyle(ButtonStyle.Success),
        new ButtonBuilder()
          .setCustomId('didnt_understand')
          .setLabel('Didn\'t Understand')
          .setStyle(ButtonStyle.Danger)
      );

    await message.reply({
      content: `A MM is a trusted member of our server handpicked by server owners. MM's are required to follow Discord's Terms of Service.

**How does middleman work?**
⨯︰ Example: Trade is NFR Crow for Robux.
• Seller gives NFR Crow to middleman
• Buyer pays seller robux (After middleman confirms receiving pet)
• Middleman gives buyer NFR Crow (After seller confirmed receiving robux)

**NOTES:**
1. You must both agree on the deal before using a middleman. Troll tickets will have consequences.
2. Specify what you're trading (e.g. FR Frost Dragon in Adopt me > $20 USD LTC). Don't just put "adopt me" in the embed.`,
      files: [attachment],
      components: [row]
    });
  }

  if (command === 'vouchconfig') {
    const hasFounderRole = message.member.roles.cache.some(role => role.name === 'Founder');
    
    if (!hasFounderRole) {
      return message.reply('You need the Founder role to use this command.');
    }

    const userMention = args[0];
    const vouchNumber = parseInt(args[1]);

    if (!userMention || isNaN(vouchNumber)) {
      return message.reply('Usage: $vouchconfig @user {number}');
    }

    const userId = userMention.replace(/[<@!>]/g, '');
    
    try {
      await pool.query(
        'INSERT INTO vouch_counts (user_id, vouch_count) VALUES ($1, $2) ON CONFLICT (user_id) DO UPDATE SET vouch_count = $2',
        [userId, vouchNumber]
      );
      await message.reply(`Vouch count for <@${userId}> has been set to ${vouchNumber}.`);
    } catch (error) {
      console.error('Error setting vouch count:', error);
      await message.reply('Failed to set vouch count.');
    }
  }

  if (command === 'vouchcount') {
    const userMention = args[0];

    if (!userMention) {
      return message.reply('Usage: $vouchcount @user');
    }

    const userId = userMention.replace(/[<@!>]/g, '');
    
    try {
      const result = await pool.query('SELECT vouch_count FROM vouch_counts WHERE user_id = $1', [userId]);
      const vouchNumber = result.rows.length > 0 ? result.rows[0].vouch_count : 0;
      await message.reply(`## <@${userId}> currently has ${vouchNumber} vouches`);
    } catch (error) {
      console.error('Error getting vouch count:', error);
      await message.reply('Failed to get vouch count.');
    }
  }
});

client.on('interactionCreate', async (interaction) => {
  if (!interaction.isButton()) return;

  const roleId = '1431066239299489946';
  const guideChannelUrl = 'https://discord.com/channels/1431064022655963249/1431066320853536829';

  if (interaction.customId === 'interested') {
    try {
      const member = interaction.member;
      const role = interaction.guild.roles.cache.get(roleId);

      if (role) {
        await member.roles.add(role);
        await interaction.reply({
          content: `Your Role Has Been Granted Check ${guideChannelUrl} for guide`,
          ephemeral: true
        });
      } else {
        await interaction.reply({
          content: 'Role not found. Please contact an administrator.',
          ephemeral: true
        });
      }
    } catch (error) {
      console.error('Error assigning role:', error);
      await interaction.reply({
        content: 'Failed to assign role. I might not have permission.',
        ephemeral: true
      });
    }
  }

  if (interaction.customId === 'not_interested') {
    try {
      const member = interaction.member;
      
      if (member.kickable) {
        await interaction.reply({
          content: 'You have been kicked for not being interested.',
          ephemeral: true
        });
        await member.kick('User clicked Not Interested button');
      } else {
        await interaction.reply({
          content: 'Cannot kick you. I might not have permission or you have higher roles.',
          ephemeral: true
        });
      }
    } catch (error) {
      console.error('Error kicking member:', error);
      await interaction.reply({
        content: 'Failed to kick. I might not have permission.',
        ephemeral: true
      });
    }
  }

  if (interaction.customId === 'fee_100') {
    await interaction.reply({
      content: `## <@${interaction.user.id}> is paying 100%`
    });
  }

  if (interaction.customId === 'fee_50') {
    await interaction.reply({
      content: `## <@${interaction.user.id}> is paying 50%`
    });
  }

  if (interaction.customId === 'confirm_trade') {
    await interaction.reply({
      content: `## <@${interaction.user.id}> Has confirmed this trade.`
    });
  }

  if (interaction.customId === 'decline_trade') {
    await interaction.reply({
      content: `## <@${interaction.user.id}> Has Declined the trade.`
    });
  }

  if (interaction.customId === 'understood') {
    await interaction.reply({
      content: `## <@${interaction.user.id}> Understood.`
    });
  }

  if (interaction.customId === 'didnt_understand') {
    await interaction.reply({
      content: `## <@${interaction.user.id}> Did not understand`
    });
  }
});
client.once("ready", () => {
  console.log(`Logged in as ${client.user.tag}`);

  // Replace with your Discord channel ID
  const channel = client.channels.cache.get("1431066253048414240");
  if (!channel) return console.log("Channel not found!");

  // Send "I'm alive!" every 30 minutes
  setInterval(() => {
    channel.send("I'm alive!");
  }, 30 * 60 * 1000); // 30 minutes
});
client.login(process.env.DISCORD_TOKEN);
